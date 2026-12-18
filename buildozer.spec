[app]

title = Умные игры
package.name = kidsgame
package.domain = org.kidsgame
source.dir = .
source.include_exts = py,ttf,png,jpg
version = 1.0

requirements = python3,kivy==2.3.0,arabic-reshaper,python-bidi

orientation = portrait
fullscreen = 0

android.permissions =
android.api = 33
android.minapi = 21
android.build_tools_version = 34.0.0
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 0
