#pragma once

#include "esphome/core/component.h"
#include "esphome/core/defines.h"
#include "esphome/core/helpers.h"
#include "sign.h"

#ifdef USE_TIME
#include "esphome/components/time/real_time_clock.h"
#endif

namespace esphome {
namespace lite_brite {

// Hosts the sign inside ESPHome. ESPHome provides Wi-Fi, OTA, logging and the
// clock; the sign keeps its own MQTT session (retained messages reach it while
// it deep-sleeps), LEDs, motion sensor, battery reading and sleep schedule.
class LiteBriteComponent : public Component {
 public:
  // Before Wi-Fi: a wake that only re-arms the motion sensor goes back to
  // sleep in a few milliseconds without starting the radio.
  float get_setup_priority() const override { return setup_priority::HARDWARE; }
  void setup() override;
  void loop() override;
  void dump_config() override;

#ifdef USE_TIME
  void set_time(time::RealTimeClock *time) { this->time_ = time; }
#endif

 protected:
  ::Sign sign_;
  HighFrequencyLoopRequester high_freq_;
#ifdef USE_TIME
  time::RealTimeClock *time_{nullptr};
#endif
};

}  // namespace lite_brite
}  // namespace esphome
