#include "lite_brite.h"

#include "esphome/core/log.h"
#include "lb/Version.h"
#include "lb_config.h"

namespace esphome {
namespace lite_brite {

static const char *const TAG = "lite_brite";

void LiteBriteComponent::setup() {
#ifdef USE_TIME
  if (this->time_ != nullptr) {
    this->time_->add_on_time_sync_callback([this]() { this->sign_.onClockSynced(); });
  }
#endif
  this->sign_.setup();
}

void LiteBriteComponent::loop() {
  this->sign_.loop();
  if (this->sign_.rendering()) {
    this->high_freq_.start();
  } else {
    this->high_freq_.stop();
  }
}

void LiteBriteComponent::dump_config() {
  ESP_LOGCONFIG(TAG, "lite-brite %s", lb::kFirmwareVersion);
  ESP_LOGCONFIG(TAG, "  Sign: %s (%s), board %s", LB_DEVICE_NAME, LB_DEVICE_ID, LB_BOARD_NAME);
  ESP_LOGCONFIG(TAG, "  MQTT broker: %s:%d", LB_MQTT_HOST, LB_MQTT_PORT);
  ESP_LOGCONFIG(TAG, "  Matrix %dx%d, LED cap %d mA", LB_MATRIX_WIDTH, LB_MATRIX_HEIGHT, LB_LED_MAX_MA);
  ESP_LOGCONFIG(TAG, "  Pins: LED data %d, LED power %d, PIR %d, battery %d", LB_PIN_LED_DATA, LB_PIN_LED_POWER,
                LB_PIN_PIR, LB_PIN_VBAT);
}

}  // namespace lite_brite
}  // namespace esphome
