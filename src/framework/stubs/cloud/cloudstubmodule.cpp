/*
 * SPDX-License-Identifier: GPL-3.0-only
 * MuseScore-CLA-applies
 *
 * MuseScore
 * Music Composition & Notation
 *
 * Copyright (C) 2021 MuseScore Limited and others
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License version 3 as
 * published by the Free Software Foundation.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program.  If not, see <https://www.gnu.org/licenses/>.
 */
#include "cloudstubmodule.h"

#include "authorizationservicestub.h"
#include "async/async.h"
#include "cloud/audiocom/iaudiocomservice.h"
#include "cloud/musescorecom/imusescorecomservice.h"
#include "modularity/ioc.h"

using namespace muse;
using namespace muse::cloud;

namespace {
template<typename T>
async::Promise<T> unsupportedRequest()
{
    return async::make_promise<T>([](auto resolve) {
        return resolve(T(make_ret(Ret::Code::NotSupported)));
    });
}

ProgressPtr unsupportedTransfer()
{
    auto progress = std::make_shared<Progress>();
    // Let the caller connect to finished() before reporting the failure.
    async::Async::call(nullptr, [progress]() {
        progress->finish(make_ret(Ret::Code::NotSupported));
    });
    return progress;
}

// Project initialization requests conversion settings even when signed out.
class ConvertServiceStub final : public IMuseScoreComConvertService
{
public:
    async::Promise<RetVal<ConvertConfig> > fetchConfig() override { return unsupportedRequest<RetVal<ConvertConfig> >(); }
    ProgressPtr uploadToConvert(const ConvertUploadDataPtr&) override { return unsupportedTransfer(); }
    async::Promise<RetVal<ConvertQueueList> > fetchQueue() override { return unsupportedRequest<RetVal<ConvertQueueList> >(); }
    async::Promise<RetVal<ConvertResult> > submitReview(ConvertType, int, ReviewRating, const QString&) override
    {
        return unsupportedRequest<RetVal<ConvertResult> >();
    }

    async::Promise<Ret> submitReviewComment(ConvertType, int, const QString&) override { return unsupportedRequest<Ret>(); }
    async::Promise<Ret> deleteConversion(ConvertType, int) override { return unsupportedRequest<Ret>(); }
};

class MuseScoreComServiceStub final : public IMuseScoreComService
{
public:
    explicit MuseScoreComServiceStub(const IAuthorizationServicePtr& auth) : m_auth(auth) {}
    IAuthorizationServicePtr authorization() override { return m_auth; }
    IMuseScoreComConvertServicePtr convert() override { return m_convert; }
    QUrl scoreManagerUrl() const override { return {}; }
    ProgressPtr uploadScore(DevicePtr, const QString&, cloud::Visibility, const QUrl&, int) override { return unsupportedTransfer(); }
    ProgressPtr uploadAudio(DevicePtr, const QString&, const QUrl&) override { return unsupportedTransfer(); }
    RetVal<ScoreInfo> downloadScoreInfo(const QUrl&) override { return make_ret(Ret::Code::NotSupported); }
    RetVal<ScoreInfo> downloadScoreInfo(int) override { return make_ret(Ret::Code::NotSupported); }
    async::Promise<ScoresList> downloadScoresList(int, int) override
    {
        return async::make_promise<ScoresList>([](auto resolve) { return resolve(ScoresList {}); });
    }

    ProgressPtr downloadScore(int, DevicePtr, const QString&, const QString&) override { return unsupportedTransfer(); }
    async::Promise<Ret> deleteScore(int) override { return unsupportedRequest<Ret>(); }

private:
    IAuthorizationServicePtr m_auth;
    IMuseScoreComConvertServicePtr m_convert = std::make_shared<ConvertServiceStub>();
};

class AudioComServiceStub final : public IAudioComService
{
public:
    explicit AudioComServiceStub(const IAuthorizationServicePtr& auth) : m_auth(auth) {}
    IAuthorizationServicePtr authorization() override { return m_auth; }
    QUrl projectManagerUrl() const override { return {}; }
    ProgressPtr uploadAudio(DevicePtr, const QString&, const QString&, const QUrl&, cloud::Visibility, bool) override
    {
        return unsupportedTransfer();
    }

    CloudInfo cloudInfo() const override { return {}; }

private:
    IAuthorizationServicePtr m_auth;
};
}

std::string CloudModule::moduleName() const
{
    return "cloud_stub";
}

void CloudModule::registerExports()
{
    auto auth = std::make_shared<AuthorizationServiceStub>();
    ioc()->registerExport<IAuthorizationService>(moduleName(), auth);
    ioc()->registerExport<IMuseScoreComService>(moduleName(), std::make_shared<MuseScoreComServiceStub>(auth));
    ioc()->registerExport<IAudioComService>(moduleName(), std::make_shared<AudioComServiceStub>(auth));
}
