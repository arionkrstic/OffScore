// SPDX-License-Identifier: GPL-3.0-only
#pragma once
#include <QCoreApplication>
#include <QFileInfo>
#include <QJsonArray>
#include <QJsonDocument>
#include <QJsonObject>
#include <QProcess>
#include <QSet>
#include <QTimer>
#include <functional>

namespace muse::audio {
// Observe PipeWire's local graph, without changing the server clock. A stream
// may be routed somewhere other than the desktop's default sink.
class OutputRateMonitor final : public QObject
{
public:
    explicit OutputRateMonitor(std::function<void(int)> apply)
    {
        settle.setSingleShot(true);
        connect(&settle, &QTimer::timeout, this, [this, apply] {
            int rate = linkedRate();
            if (rate >= 44100 && rate <= 192000 && rate != last) {
                last = rate;
                apply(rate);
            }
        });
        connect(&monitor, &QProcess::readyReadStandardOutput, this, [this] {
            pending += monitor.readAllStandardOutput();
            // pw-dump -m emits successive pretty-printed JSON arrays.
            qsizetype end;
            while ((end = pending.indexOf("\n]\n")) >= 0) {
                auto batch = QJsonDocument::fromJson(pending.left(end + 3)).array();
                pending.remove(0, end + 3);
                for (auto entry : batch) {
                    ingest(entry.toObject());
                }
                int rate = linkedRate();
                if (rate != candidate) {
                    candidate = rate;
                    settle.start(350);
                }
            }
            if (pending.size() > 8 * 1024 * 1024) {
                monitor.kill();
            }
        });
        connect(&monitor, &QProcess::finished, this, [this] {
            settle.stop();
            pending.clear();
            clients.clear(); streams.clear(); links.clear(); sinks.clear();
            allowed.clear();
            clockRate = forced = last = candidate = 0;
            QTimer::singleShot(5000, this, [this] { start(); });
        });
        monitor.setStandardErrorFile(QProcess::nullDevice());
        start();
    }
    ~OutputRateMonitor() override
    {
        monitor.disconnect(this);
        if (monitor.state() != QProcess::NotRunning) {
            monitor.kill();
            monitor.waitForFinished(500);
        }
    }
private:
    void start()
    {
        monitor.start("/usr/bin/pw-dump", { "-N", "-m" });
    }
    void ingest(const QJsonObject& obj)
    {
        const int id = obj["id"].toInt(-1);
        if (obj["info"].isNull()) {
            clients.remove(id); streams.remove(id); links.remove(id); sinks.remove(id);
            return;
        }
        if (obj["props"].toObject()["metadata.name"].toString() == "settings") {
            for (auto value : obj["metadata"].toArray()) {
                const auto item = value.toObject();
                if (item["subject"].toInt() != 0) continue;
                if (item["key"].toString() == "clock.force-rate") forced = item["value"].toVariant().toInt();
                if (item["key"].toString() == "clock.rate") clockRate = item["value"].toVariant().toInt();
                if (item["key"].toString() == "clock.allowed-rates") {
                    allowed.clear();
                    const auto value = item["value"];
                    if (value.isArray()) {
                        for (auto r : value.toArray()) allowed.insert(r.toInt());
                    } else {
                        auto text = value.toString().remove('[').remove(']').replace(',', ' ').simplified();
                        for (const auto& token : text.split(' ', Qt::SkipEmptyParts)) {
                            if (token.toInt() > 0) allowed.insert(token.toInt());
                        }
                    }
                }
            }
        }
        const auto info = obj["info"].toObject();
        const auto props = info["props"].toObject();
        const auto cls = props["media.class"].toString();
        const auto type = obj["type"].toString();
        if (type.endsWith(":Client") && props["pipewire.sec.pid"].toVariant().toLongLong() == QCoreApplication::applicationPid()) {
            clients.insert(id);
        } else if (type.endsWith(":Link") && info.contains("output-node-id")) {
            links[id] = { info["output-node-id"].toInt(), info["input-node-id"].toInt() };
        } else if (type.endsWith(":Node")) {
            if (cls == "Stream/Output/Audio") streams[id] = props["client.id"].toVariant().toInt();
            if (cls == "Audio/Sink" || sinks.contains(id)) {
                auto& rate = sinks[id];
                auto params = info["params"].toObject();
                if (params.contains("Format")) {
                    const auto formats = params["Format"].toArray();
                    rate = formats.isEmpty() ? 0 : formats.first().toObject()["rate"].toInt();
                }
                if (!rate) rate = props["audio.rate"].toVariant().toInt();
            }
        }
    }
    int linkedRate() const
    {
        QSet<int> rates;
        for (auto edge : links) {
            if (clients.contains(streams.value(edge.first, -1)) && sinks.contains(edge.second)) {
                const auto sinkRate = sinks.value(edge.second);
                // A virtual sink can advertise a format the graph cannot run.
                const bool usable = sinkRate && (allowed.isEmpty() || allowed.contains(sinkRate));
                rates.insert(forced ? forced : (usable ? sinkRate : clockRate));
            }
        }
        return rates.size() == 1 ? *rates.begin() : 0;
    }
    QSet<int> clients, allowed;
    QHash<int, int> streams, sinks;
    QHash<int, QPair<int, int>> links;
    int clockRate = 0, forced = 0, last = 0, candidate = 0;
    QByteArray pending;
    QTimer settle;
    QProcess monitor;
};
}
