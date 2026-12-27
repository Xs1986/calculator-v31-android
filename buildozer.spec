[app]
title = 简易计算器 V3.1
package.name = calculatorv31
package.domain = com.xs1986
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,txt
version = 3.1.0
requirements = python3==3.13.2,kivy
orientation = portrait
fullscreen = 0
android.permissions =
android.api = 35
android.minapi = 23
android.archs = arm64-v8a
android.accept_sdk_license = True
android.allow_backup = True
p4a.bootstrap = sdl2

[buildozer]
log_level = 2
warn_on_root = 1
