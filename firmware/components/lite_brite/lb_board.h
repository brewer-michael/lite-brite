#pragma once

#include <cstdint>

#include "lb/Policy.h"

// Board-level I/O: wake reason, motion sensor, battery and USB sensing, and
// deep sleep. Pins come from lb_config.h (set by the device YAML).
namespace board {

lb::WakeReason wakeReason();

// Configures sensor inputs. Call early in setup().
void begin();

bool hasMotionSensor();
bool motionNow();  // the PIR output is active right now

bool hasBatterySense();
uint16_t batteryMillivolts();  // averaged; 0 if there's no battery sense pin

bool hasUsbSense();
bool usbPower();  // false if there's no VBUS sense pin

// Seconds on the RTC counter: keeps counting through deep sleep, restarts at
// power-on, and (unlike the wall clock) never jumps when the time is set.
// Use it for scheduling; use the wall clock only for message expiry.
int64_t uptimeSeconds();

// Enters deep sleep. Wakes after `seconds` (0 = no timer) and, if armMotion,
// when the PIR output goes active. Never returns.
[[noreturn]] void deepSleep(uint32_t seconds, bool armMotion);

// From now on deepSleep() shuts ESPHome down cleanly first. Call once setup is
// past the early re-arm naps.
void teardownOnSleep();

}  // namespace board
