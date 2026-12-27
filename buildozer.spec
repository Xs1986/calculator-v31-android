[app]
p4a.branch = master
title = 简易计算器 V3.1
package.name = calculatorv31
package.domain = com.xs1986
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,txt
version = 3.1.0
requirements = hostpython3==3.12.9,python3==3.12.9,kivy
orientation = portrait
fullscreen = 0
android.permissions =
android.api = 35
android.minapi = 26
android.ndk = 28c
android.archs = arm64-v8a
android.accept_sdk_license = True
android.allow_backup = True
p4a.bootstrap = sdl2

[buildozer]
log_level = 2
warn_on_root = 1