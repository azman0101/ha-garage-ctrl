#pragma once
#include "esphome/components/logger/logger.h"
#include "esphome/components/openthread/openthread.h"
#include "esphome/core/application.h"
#include "esphome/core/component.h"
#include "protocol.h"

namespace esphome::thread_usb {

class ThreadUsb final : public Component {
 public:
  void set_doors(const char *(*doors)(const char *)) { this->reader_.doors = doors; }
  float get_setup_priority() const override { return setup_priority::LATE; }

  void loop() override {
    if (this->rebooting_) return;
    auto *thread = openthread::global_openthread_component;
    if (thread->is_failed() || !thread->is_lock_initialized()) return;
    if (!this->started_) {
      auto lock = openthread::InstanceLock::try_acquire(10);
      if (!lock) return;
      usb_pairing::start(lock.get_instance());
      this->started_ = true;
    }
    const uint32_t now = App.get_loop_component_start_time();
    if (this->reader_.pending() && now - this->last_ > 2000) this->reader_.wipe();
    for (uint8_t c; logger::global_logger->console_read(c);) {
      this->last_ = now;
      usb_pairing::Action action;
      {
        auto lock = openthread::InstanceLock::acquire();
        action = this->reader_.feed(c, lock.get_instance());
      }
      if (action == usb_pairing::Action::NONE) continue;
      this->send_(this->reader_.reply, action == usb_pairing::Action::DOORS ? "DOORS" : "THREAD");
      if (action == usb_pairing::Action::REBOOT) this->reboot_();
      if (action == usb_pairing::Action::ERASE) this->erase_();
      if (this->rebooting_) return;
    }
  }

 protected:
  void send_(const char *text, const char *about = "THREAD") {
    char b[56];
    int n = snprintf(b, sizeof b, "\n!%s %s\n", about, text);
    logger::global_logger->console_write(reinterpret_cast<uint8_t *>(b), n);
  }
  void reboot_() {
    this->rebooting_ = true;
    this->set_timeout(500, [] { App.safe_reboot(); });  // laisse partir la reponse
  }
  // Connectee, la carte retire d'abord son nom du routeur : sinon il resterait reserve a l'ancienne cle.
  void erase_() {
    this->rebooting_ = true;
    static ThreadUsb *self = this;
    static auto finish = [] {
      self->cancel_timeout(1);
      {
        auto lock = openthread::InstanceLock::acquire();
        if (!usb_pairing::erase(lock.get_instance())) self->send_("ERR store");
      }
      App.safe_reboot();
    };
    this->set_timeout(1, 10000, [] { finish(); });
    if (openthread::global_openthread_component->is_connected())
      openthread::global_openthread_component->on_factory_reset([] { finish(); });
    else
      this->set_timeout(1, 500, [] { finish(); });
  }

  usb_pairing::Reader reader_;
  uint32_t last_{0};
  bool started_{false};
  bool rebooting_{false};
};

}  // namespace esphome::thread_usb
