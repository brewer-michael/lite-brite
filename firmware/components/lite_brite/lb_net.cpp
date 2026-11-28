#include "lb_net.h"

#include <sys/time.h>

#include <ctime>

#include "esphome/components/wifi/wifi_component.h"

namespace net {

namespace {

constexpr time_t kPlausibleTime = 1735689600;         // 2025-01-01
constexpr int64_t kLatestPlausibleTime = 4102444800;  // 2100-01-01

}  // namespace

bool wifiConnected() {
  return esphome::wifi::global_wifi_component != nullptr && esphome::wifi::global_wifi_component->is_connected();
}

int rssi() { return wifiConnected() ? esphome::wifi::global_wifi_component->wifi_rssi() : 0; }

bool clockIsSet() { return std::time(nullptr) > kPlausibleTime; }

int64_t wallClock() { return static_cast<int64_t>(std::time(nullptr)); }

void setClockAtLeast(int64_t unixSeconds) {
  if (unixSeconds <= kPlausibleTime || unixSeconds >= kLatestPlausibleTime) return;
  if (unixSeconds <= static_cast<int64_t>(std::time(nullptr))) return;
  timeval tv;
  tv.tv_sec = static_cast<time_t>(unixSeconds);
  tv.tv_usec = 0;
  settimeofday(&tv, nullptr);
}

}  // namespace net
