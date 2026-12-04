/* Portrait of Ruin Dual: no Wi-Fi and no local multiplayer.
 *
 * SeedlessDS links melonDS's Wi-Fi (C++) and an ENet transport for local
 * play. Portrait of Ruin's co-op and shop modes need them, but this app
 * doesn't offer those; leaving them out keeps the library plain C.
 * Every stand-in returns 0: callers test some (wifi_core_reset != 0 is a
 * fatal reset), so none may return garbage. Used by both builds. */
#include <stdint.h>

int seedless_mp_game_started(int firmware) { (void)firmware; return 0; }
void seedless_mp_game_stopped(void) {}
int wifi_core_active(void) { return 0; }
int wifi_core_client_pacing(void) { return 0; }
int wifi_core_flush(void) { return 0; }
int wifi_core_power(void) { return 0; }
int wifi_core_prepare_firmware(void) { return 0; }
uint16_t wifi_core_read(uint32_t a) { (void)a; return 0; }
int wifi_core_release(void) { return 0; }
int wifi_core_reset(void) { return 0; }
int wifi_core_write(void) { return 0; }
int wifi_wm_blocks(void) { return 0; }
void wifi_wm_capture(uint32_t w) { (void)w; }
int wifi_wm_clear(void) { return 0; }
int wifi_wm_frame(void) { return 0; }
int wifi_wm_host_pending(void) { return 0; }
int wifi_wm_needs_guest_cycles(void) { return 0; }
int wifi_wm_poll(void) { return 0; }
int wifi_wm_poll_host(void) { return 0; }
int wifi_wm_vblank(void) { return 0; }
__attribute__((weak)) int platform_config_record_reset(void) { return 0; }
