[app]

title = باسم
package.name = basan
package.domain = com.basan.game

version = 1.0

source.dir = .
source.include_exts = py,png,jpg,json,ttf,otf

orientation = landscape
fullscreen = 1

[buildozer]
log_level = 2
warn_on_root = 1

[园buildozer]

build_dir = ./.buildozer
bin_dir = ./bin

android.permissions = INTERNET,ACCESS_WIFI_STATE,ACCESS_NETWORK_STATE
android.archs = arm64-v8a,armeabi-v7a
android.api = 27
android.minapi = 21
android.accept_sdk_license = True
android.ndk_api = 21

p4a.bootstrap = sdl2
requirements = python3,sdl2,pygame
