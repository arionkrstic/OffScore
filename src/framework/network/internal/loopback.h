// SPDX-License-Identifier: GPL-3.0-only
#pragma once

#include <arpa/inet.h>
#include <string>

namespace muse::network {
// Parse literals only: resolving a hostname would itself permit outbound traffic.
inline bool isLoopbackLiteral(const std::string& host)
{
    if (host.find('\0') != std::string::npos) {
        return false;
    }

    in_addr ipv4 {};
    if (inet_pton(AF_INET, host.c_str(), &ipv4) == 1) {
        return (ntohl(ipv4.s_addr) >> 24) == 127;
    }

    in6_addr ipv6 {};
    return inet_pton(AF_INET6, host.c_str(), &ipv6) == 1 && IN6_IS_ADDR_LOOPBACK(&ipv6);
}
}
