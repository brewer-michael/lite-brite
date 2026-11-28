#pragma once

#include <cstdint>

// Network and clock helpers. ESPHome's wifi component owns the connection
// (credentials from Home Assistant's ESPHome secrets, fast connect, static IP)
// and its sntp time component sets the clock; the sign only asks about them.
namespace net {

bool wifiConnected();
int rssi();

// True once the clock holds a plausible current time.
bool clockIsSet();

// The wall clock in unix seconds (meaningful once clockIsSet()).
int64_t wallClock();

// Moves the clock forward to `unixSeconds` if it's behind (never backward).
// Times before 2025 or after 2100 are ignored.
void setClockAtLeast(int64_t unixSeconds);

}  // namespace net
