/** @odoo-module */

import { patch } from "@web/core/utils/patch";
import { PosStore } from "@point_of_sale/app/store/pos_store";

const NON_IDLE_EVENTS = [
  "mousemove",
  "mousedown",
  "touchstart",
  "touchend",
  "touchmove",
  "click",
  "scroll",
  "keypress",
];


let IDLE_TIMER_SETTER;

patch(PosStore.prototype, {
  async setup() {
    await super.setup(...arguments);
    if (this.config.auto_lock_enabled) {
      this.lastActivityTime = Date.now();
      this.setActivityListeners();
      this.startAutoLockTimer();
    }
  },

  setActivityListeners() {
    IDLE_TIMER_SETTER = () => this.resetActivityTimer();
    for (const event of NON_IDLE_EVENTS) {
      window.addEventListener(event, IDLE_TIMER_SETTER);
    }
  },

  resetActivityTimer() {
    this.lastActivityTime = Date.now();
  },

  startAutoLockTimer() {
    setInterval(() => {
      if (this.config.auto_lock_enabled) {
        const idleTime = Date.now() - this.lastActivityTime;
        const lockTimeMs = this.config.auto_lock_time * 1000;
        if (idleTime >= lockTimeMs && this.get_cashier()) {
          this.reset_cashier();
          this.showTempScreen('LoginScreen', {
            resolve: () => {
              this.resetActivityTimer();
            },
            reject: () => {
              this.resetActivityTimer();
            }
          });
        }
      }
    }, 3000);
  },


});