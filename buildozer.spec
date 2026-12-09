[app]

title = Юридический консультант
package.name = legalassistant
package.domain = org.vgtu

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,db

version = 0.1

requirements = python3,kivy==2.3.0,kivymd==1.2.0,requests,urllib3,charset-normalizer,idna,certifi,pillow

orientation = portrait
fullscreen = 0

android.permissions = INTERNET,ACCESS_NETWORK_STATE
android.api = 33
android.minapi = 21
android.archs = 33.0.2
android.ndk_api = 21
android.uses_cleartext_traffic = True

[buildozer]

log_level = 2
warn_on_root = 1