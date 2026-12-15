"""Run the production release handler against entity and settings page contexts."""
from pathlib import Path
import re
import subprocess
import tempfile
import textwrap
import unittest


class InputRouting(unittest.TestCase):
    def test_settings_presses_are_not_consumed_by_entity_controls(self):
        root = Path(__file__).resolve().parents[1]
        source = (root / 'packages/base/input.yaml').read_text()
        start = source.index('                  if (id(sleep_mode_state)) {', source.index('    on_release:'))
        body = textwrap.dedent(source[start:source.index('\n              - if:', start)])
        scripts = (root / 'packages/features/normal_mode/normal_mode_scripts.yaml').read_text()
        start = scripts.index('      - lambda: |-\n', scripts.index('  - id: adjust_normal_entity_control')) + len('      - lambda: |-\n')
        rotation = textwrap.dedent(scripts[start:scripts.index('\n  - id:',start)])
        start = scripts.index('          id(normal_device_detail_active) = true;', scripts.index('  - id: enter_normal_switch_detail'))
        entry = textwrap.dedent(scripts[start:scripts.index('          if (detail_kind == NORMAL_DEVICE_DETAIL_KIND_SETTINGS)', start)])
        start = scripts.index('          const bool active =', scripts.index('  - id: refresh_normal_media_overlay'))
        overlay = textwrap.dedent(scripts[start:scripts.index('          onx_media::transport.observe', start)])
        start = source.index('              if (id(screen_off_state)', source.index('// A control with one quick action, run directly'))
        direct_due = textwrap.dedent(source[start:source.index('\n          then:', start)])
        start = source.index('                const auto entity', start)
        direct_run = textwrap.dedent(source[start:source.index('\n      - if:', start)])
        header = (root / 'custom_logic.h').read_text()
        start = header.index('enum NormalDeviceDetailKind')
        kinds = header[start:header.index('};', start) + 2]
        code = r'''
#include "onx_media_state.h"
#include "onx_timer_state.h"
#include <cassert>
#include <string>
#define id(name) name
#define ESP_LOGI(...) ((void)0)
#define ESP_LOGW(...) ((void)0)
KINDS
uint32_t clock_ms=2000;
uint32_t millis(){return clock_ms;}
bool sleep_mode_state=false,sleep_wakeup_pending=false,standby_wakeup_pending=false;
bool screen_off_state=false,key_long_press_handled=false,detail_long_press_exit_fired=false;
bool normal_clear_wifi_allowed=true,ha_light_active=false,ha_light_selected_slider=false,normal_knob_event_pass=true;
struct Key {bool state=false;uint32_t event_time_ms(){return clock_ms;}bool is_physically_pressed(){return state;}} key_btn;
bool normal_device_detail_active=true,normal_device_detail_online=true,normal_ha_api_connected=true;
bool normal_device_detail_curtain_adjust_active=false,normal_detail_light_mode_adjusting=false,normal_detail_light_mode_rotated=false;
bool normal_detail_exit_switch_ready=false,normal_detail_exit_light_ready=false,normal_detail_exit_settings_ready=false,normal_detail_exit_allowed=false;
int normal_device_detail_kind=5,normal_device_detail_index=0,normal_page_index=1,normal_detail_light_mode_count=0;
uint32_t key_press_started_ms=1900,key_last_release_ms=0;
std::string configured_entity="media_player.room",bound_action;
struct UI {
 bool is_normal_mode_active(){return true;} bool is_standby_active(){return false;}
 std::string get_normal_device_entity_id(int){return configured_entity;}
 void notify_user_activity(){}
} ui;auto *ui_presenter=&ui;
struct Mode {bool is_provisioning_mode_enabled(){return false;}} mode;auto *mode_manager=&mode;
struct Script {
 unsigned calls{0};bool previous=false;std::string entity,value;
 void execute(int,bool prev){++calls;previous=prev;}
 void execute(std::string,std::string e,std::string v){++calls;entity=e;value=v;}
 template<class... T> void execute(T...){++calls;}
 void turn_off(){}
} exit_standby_mode,ha_screen_off,retry_normal_entity_state,refresh_normal_automation_detail_page,
  emit_normal_media_track,emit_configured_press_action,refresh_normal_light_detail_page,request_normal_weather_forecast,
  emit_normal_playlist_action,refresh_normal_playlist,knob_voice_timer_command;
namespace custom_logic_entity_sub {
struct Detail {int weather_page=0,forecast_count=0;bool received{true},available{true},google_timer{false};std::string state="playing",timer_source;} detail;
std::string control_preview;
Detail *entity_detail(const std::string &){return &detail;}
bool is_voice_timer(const Detail *d){return d != nullptr && d->google_timer && !d->timer_source.empty();}
void select_control_entity(const std::string &){}
}
namespace onx_controls {
unsigned presses=0,rotations=0,cycles=0,resumes=0;
std::string shown_value(const std::string &id){return id+":shown";}
bool resumable=false;
bool resume_idle_media(const std::string &){if(!resumable)return false;++resumes;return true;}
void rotate(const std::string &,int){++rotations;}
void cycle(const std::string &,int){++cycles;}
bool handles(const std::string &s){return s.rfind("media_player.",0)==0||s.rfind("climate.",0)==0;}
void press(const std::string &){++presses;}
}
bool playlist_enabled=false;
onx_playlist::Config playlist;
namespace onx_entity_config {
std::string action_for_ui(int){return bound_action;}
const onx_playlist::Config *playlists_for_ui(int,const std::string &entity){return playlist_enabled && entity.rfind("media_player.",0)==0 ? &playlist : nullptr;}
}
void release(){
BODY
}
void turn(int direction){
ROTATION
}
bool direct_due(){
DIRECT_DUE
}
void direct_run(){
DIRECT_RUN
}
void enter_detail(int detail_kind){
ENTRY
}
bool normal_media_title=false,normal_playlist_overlay=true;
constexpr int LV_OBJ_FLAG_HIDDEN=1;
bool lv_obj_has_flag(bool hidden,int){return hidden;}
bool transport_visible(){
 const std::string entity=configured_entity;
 auto *detail=&custom_logic_entity_sub::detail;
OVERLAY
 return active;
}
void reset(){
 key_long_press_handled=false;detail_long_press_exit_fired=false;
 playlist_enabled=false;onx_playlist::browser.clear();key_press_started_ms=1900;
 emit_normal_playlist_action.calls=0;
 retry_normal_entity_state.calls=emit_normal_media_track.calls=emit_configured_press_action.calls=onx_controls::presses=0;
 bound_action.clear();normal_device_detail_online=true;key_btn.state=false;normal_knob_event_pass=true;normal_clear_wifi_allowed=true;
 onx_controls::rotations=onx_controls::cycles=0;custom_logic_entity_sub::detail.state="playing";
 custom_logic_entity_sub::detail.received=custom_logic_entity_sub::detail.available=true;
}
int main(){
 for(int kind : {NORMAL_DEVICE_DETAIL_KIND_SETTINGS,NORMAL_DEVICE_DETAIL_KIND_SETTINGS_WIFI,
                 NORMAL_DEVICE_DETAIL_KIND_SETTINGS_BRIGHTNESS,NORMAL_DEVICE_DETAIL_KIND_SETTINGS_KNOB,
                 NORMAL_DEVICE_DETAIL_KIND_SETTINGS_CONNECTION}){
  normal_device_detail_kind=kind;
  for(bool available : {true,false}){
   reset();normal_device_detail_online=available;custom_logic_entity_sub::detail.available=available;
   configured_entity="media_player.room";bound_action="script.test";
   release();
   assert(!key_long_press_handled);
   assert(!retry_normal_entity_state.calls&&!onx_controls::presses&&!emit_configured_press_action.calls);
   reset();configured_entity="climate.room";release();assert(!key_long_press_handled&&!onx_controls::presses);
  }
 }
 reset();normal_device_detail_kind=NORMAL_DEVICE_DETAIL_KIND_AUTOMATION;
 configured_entity="climate.room";release();assert(onx_controls::presses==1&&key_long_press_handled);
 reset();configured_entity="media_player.room";release();assert(onx_controls::presses==1&&key_long_press_handled);
 reset();normal_device_detail_online=false;release();assert(retry_normal_entity_state.calls==1&&key_long_press_handled);
 reset();configured_entity="sensor.room";bound_action="script.test";release();assert(emit_configured_press_action.calls==1);
 for(const auto &action : {"script.start_music","automation.start_music"}){
  reset();configured_entity="media_player.room";custom_logic_entity_sub::detail.state="idle";bound_action=action;
  release();assert(emit_configured_press_action.calls==1&&!onx_controls::presses);
 }
 reset();custom_logic_entity_sub::detail.state="off";bound_action="none";release();assert(!emit_configured_press_action.calls&&!onx_controls::presses);
 reset();custom_logic_entity_sub::detail.state="paused";bound_action="script.start_music";release();assert(onx_controls::presses==1&&!emit_configured_press_action.calls);
 for(int direction : {-1,1}){
  reset();key_btn.state=true;turn(direction);assert(emit_normal_media_track.calls==1&&emit_normal_media_track.previous==(direction<0));
  assert(!normal_clear_wifi_allowed&&key_long_press_handled&&!onx_controls::cycles&&!onx_controls::rotations);
  key_btn.state=false;release();assert(!onx_controls::presses&&!emit_configured_press_action.calls);
 }
 reset();configured_entity="weather.home";custom_logic_entity_sub::detail.forecast_count=2;
 custom_logic_entity_sub::detail.weather_page=0;turn(-1);assert(custom_logic_entity_sub::detail.weather_page==4);
 turn(1);assert(custom_logic_entity_sub::detail.weather_page==0);
 release();assert(request_normal_weather_forecast.calls==1&&custom_logic_entity_sub::detail.weather_page==2&&key_long_press_handled);
 reset();configured_entity="media_player.room";turn(1);assert(onx_controls::rotations==1&&!emit_normal_media_track.calls);
 // A long-press exit followed by automatic media entry has no new button press.
 // Execute the production entry initialization, then exercise both directions.
 reset();configured_entity="media_player.room";detail_long_press_exit_fired=true;
 turn(1);assert(!onx_controls::rotations);
 enter_detail(NORMAL_DEVICE_DETAIL_KIND_AUTOMATION);
 assert(!detail_long_press_exit_fired&&key_long_press_handled);
 turn(1);turn(-1);assert(onx_controls::rotations==2&&!emit_normal_media_track.calls);
 // Pause feedback belongs to the player, never over playlists or the hold cue.
 for(const auto &state : {"playing","paused"}){
  reset();custom_logic_entity_sub::detail.state=state;assert(transport_visible());
  onx_playlist::browser.toggle(configured_entity);assert(!transport_visible());
  onx_playlist::browser.clear();normal_playlist_overlay=false;assert(!transport_visible());
  normal_playlist_overlay=true;assert(transport_visible());
 }
 normal_device_detail_kind=NORMAL_DEVICE_DETAIL_KIND_SETTINGS;reset();turn(1);assert(!onx_controls::rotations&&!onx_controls::cycles&&!emit_normal_media_track.calls);
 reset();normal_device_detail_kind=NORMAL_DEVICE_DETAIL_KIND_AUTOMATION;
 configured_entity="media_player.room";playlist_enabled=true;playlist.count=2;
 key_press_started_ms=1000;release();
 assert(onx_playlist::browser.open&&key_long_press_handled&&!onx_controls::presses&&!emit_normal_playlist_action.calls);
 key_long_press_handled=false;key_press_started_ms=1900;turn(1);
 assert(onx_playlist::browser.selected==1&&!onx_controls::rotations&&!emit_normal_media_track.calls);
 release();assert(emit_normal_playlist_action.calls==1&&!onx_controls::presses&&!onx_playlist::browser.open);
 // Quick actions receive the opened control and the value it shows.
 assert(emit_normal_playlist_action.entity=="media_player.room"&&emit_normal_playlist_action.value=="media_player.room:shown");
 key_long_press_handled=false;key_press_started_ms=1900;release();
 assert(!onx_playlist::browser.open&&emit_normal_playlist_action.calls==1);
 reset();playlist_enabled=true;key_press_started_ms=1801;release();
 assert(!onx_playlist::browser.open&&onx_controls::presses==1);
 reset();playlist_enabled=true;key_press_started_ms=501;release();
 assert(onx_playlist::browser.open&&!onx_controls::presses);
 reset();playlist_enabled=true;normal_device_detail_online=false;key_press_started_ms=1000;release();
 assert(!onx_playlist::browser.open&&!emit_normal_playlist_action.calls);
 reset();playlist_enabled=true;onx_playlist::browser.toggle(configured_entity);key_btn.state=true;turn(1);
 assert(!emit_normal_media_track.calls&&key_long_press_handled);
 key_btn.state=false;release();assert(!emit_normal_playlist_action.calls&&!onx_controls::presses);


 // An idle player that still has a track (Music Assistant/Echo after a pause) resumes on a short press;
 // a configured playlist action or a player with nothing loaded keeps the existing behavior.
 reset();onx_controls::resumable=true;onx_controls::resumes=0;custom_logic_entity_sub::detail.state="idle";
 configured_entity="media_player.room";playlist_enabled=true;key_press_started_ms=clock_ms-100;release();
 assert(onx_controls::resumes==1&&!onx_playlist::browser.open&&!onx_controls::presses);
 onx_controls::resumable=false;onx_controls::resumes=0;reset();custom_logic_entity_sub::detail.state="idle";
 configured_entity="media_player.room";playlist_enabled=true;key_press_started_ms=clock_ms-100;release();
 assert(onx_controls::resumes==0&&!onx_controls::presses);
 // A voice satellite timer: a ~1 s hold cancels its next timer; a short press does not.
 reset();normal_device_detail_kind=NORMAL_DEVICE_DETAIL_KIND_AUTOMATION;configured_entity="sensor.kitchen_timers";
 custom_logic_entity_sub::detail.google_timer=true;custom_logic_entity_sub::detail.timer_source="sensor.kitchen_pe_timer_feed";custom_logic_entity_sub::detail.state="active";
 knob_voice_timer_command.calls=0;key_press_started_ms=clock_ms-1000;release();
 assert(knob_voice_timer_command.calls==1&&knob_voice_timer_command.previous&&key_long_press_handled&&!detail_long_press_exit_fired);
 reset();custom_logic_entity_sub::detail.google_timer=true;custom_logic_entity_sub::detail.timer_source="sensor.kitchen_pe_timer_feed";knob_voice_timer_command.calls=0;release();
 assert(!knob_voice_timer_command.calls);
 custom_logic_entity_sub::detail.google_timer=false;custom_logic_entity_sub::detail.timer_source.clear();
 // Optional direct run: one quick action fires once at DIRECT_MS while the knob is still held,
 // and the rest of that hold does nothing more (no list, no release action, no reset).
 reset();onx_playlist::direct.enabled=1;normal_device_detail_kind=NORMAL_DEVICE_DETAIL_KIND_AUTOMATION;
 configured_entity="media_player.room";playlist_enabled=true;playlist.count=1;key_btn.state=true;
 key_press_started_ms=clock_ms-(onx_playlist::DIRECT_MS-1);assert(!direct_due());
 key_press_started_ms=clock_ms-onx_playlist::DIRECT_MS;assert(direct_due());direct_run();
 assert(emit_normal_playlist_action.calls==1&&key_long_press_handled&&!normal_clear_wifi_allowed);
 assert(emit_normal_playlist_action.entity=="media_player.room"&&emit_normal_playlist_action.value=="media_player.room:shown");
 assert(!direct_due());
 key_btn.state=false;key_press_started_ms=clock_ms-1500;release();
 assert(emit_normal_playlist_action.calls==1&&!onx_playlist::browser.open&&!onx_controls::presses);
 // Released before it ran: cancelled, and never the list or a press.
 reset();onx_playlist::direct.enabled=1;playlist_enabled=true;playlist.count=1;key_press_started_ms=clock_ms-500;release();
 assert(key_long_press_handled&&!onx_playlist::browser.open&&!onx_controls::presses&&!emit_normal_playlist_action.calls);
 // A short press still presses.
 reset();onx_playlist::direct.enabled=1;playlist_enabled=true;playlist.count=1;key_press_started_ms=clock_ms-100;release();
 assert(onx_controls::presses==1&&!emit_normal_playlist_action.calls);
 // Offline: no direct run.
 reset();onx_playlist::direct.enabled=1;playlist_enabled=true;playlist.count=1;normal_device_detail_online=false;
 key_btn.state=true;key_press_started_ms=clock_ms-onx_playlist::DIRECT_MS;assert(!direct_due());
 // Two quick actions, or the option off: the list opens as before.
 reset();onx_playlist::direct.enabled=1;playlist_enabled=true;playlist.count=2;key_btn.state=true;
 key_press_started_ms=clock_ms-onx_playlist::DIRECT_MS;assert(!direct_due());
 key_btn.state=false;release();assert(onx_playlist::browser.open&&!emit_normal_playlist_action.calls);
 reset();onx_playlist::direct.enabled=0;playlist_enabled=true;playlist.count=1;key_btn.state=true;
 key_press_started_ms=clock_ms-onx_playlist::DIRECT_MS;assert(!direct_due());
 key_btn.state=false;release();assert(onx_playlist::browser.open&&!emit_normal_playlist_action.calls);
}
'''.replace('KINDS', kinds).replace('BODY', body).replace('ROTATION', rotation).replace('ENTRY', entry).replace('OVERLAY', overlay).replace('DIRECT_DUE', direct_due).replace('DIRECT_RUN', direct_run)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            (path / 'test.cpp').write_text(code)
            subprocess.run(['c++', '-std=c++17', '-I' + str(root), str(path / 'test.cpp'), '-o', str(path / 'test')], check=True)
            subprocess.run([str(path / 'test')], check=True)


if __name__ == '__main__':
    unittest.main()
