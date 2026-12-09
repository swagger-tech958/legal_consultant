[app]

# (str) Title of your application
title = Юридический консультант

# (str) Package name
package.name = legalassistant

# (str) Package domain (needed for android/ios packaging)
package.domain = org.vgtu

# (str) Source code where the main.py live
source.dir = .

# (list) Source files to include (let empty to include all the files)
source.include_exts = py,png,jpg,kv,atlas,json,db

# (list) List of inclusions using pattern matching
source.include_patterns = data/*

# (str) Application versioning (method 1)
version = 0.1

# (list) Application requirements
# comma separated e.g. requirements = sqlite3,kivy
requirements = python3,kivy==2.3.0,kivymd==1.2.0,requests,urllib3,charset-normalizer,idna,certifi,pillow,sdl2_ttf

# (str) Presplash of the application
#presplash.filename = %(source.dir)s/data/presplash.png

# (str) Icon of the application
#icon.filename = %(source.dir)s/data/icon.png

# (str) Supported orientation (one of landscape, sensorLandscape, portrait or all)
orientation = portrait

# (list) List of restrictions
# разрешаем HTTP-трафик в локальную сеть к Ollama
android.uses_cleartext_traffic = True

# (bool) Indicate if the application should be fullscreen or not
fullscreen = 0

# (string) Presplash background color (for android)
#android.presplash_color = #FFFFFF

# (string) Adaptive icon of the application (used if android.adaptive_icon.foreground is set)
#android.adaptive_icon.background = #FFFFFF

# (list) Permissions
android.permissions = INTERNET,ACCESS_NETWORK_STATE

# (int) Target Android API, should be as high as possible.
android.api = 33

# (int) Minimum API your APK will support.
android.minapi = 21

# (int) Android SDK version to use
android.sdk = 33

# (str) Android NDK version to use
#android.ndk = 25b

# (int) Android NDK API to use. This is the minimum API you want your APP to support,
# default is same as android.minapi
android.ndk_api = 21

# (str) Android build-tools version to use
android.build_tools_version = 33.0.2

# (bool) Use --private data storage (True) or --dir public storage (False)
android.private_storage = True

# (str) Android entry point, default is ok for Kivy-based app
#android.entrypoint = org.kivy.android.PythonActivity

# (list) List of Java .jar files to add to the libs so that they can be included in your APK
#android.add_jars = foo.jar,bar.jar,path/to/more/*.jar

# (list) List of Java files to add to the android project (can be str or a list of strings)
#android.add_src =

# (list) Android AAR archives to add
#android.add_aars =

# (list) Put these files or directories in the apk assets directory.
# Either form for this can be used:
#     1. a file relative to this .spec file, e.g. ./images/my_logo.png
#     2. a directory relative to this .spec file, e.g. ./images/
#android.assets =

# (list) Gradle dependencies to add
#android.gradle_dependencies =

# (bool) Enable AndroidX support. Enable when 'android.gradle_dependencies'
# contains an 'androidx' dependency, or when using KivyMD 1.2+ / modern AndroidX libs.
android.enable_androidx = True

# (list) copy libs to this folder after build
#android.copy_libs = libs

# (list) The Android archs to deploy for, choices: armeabi-v7a, arm64-v8a, x86, x86_64
android.archs = arm64-v8a

# (bool) allows auto backup of Android application data (only on API 23+)
android.allow_backup = True

# (str) XML file for custom backup rules (see android.allow_backup)
#android.backup_rules =

# (str) If you need to insert variables into your AndroidManifest.xml
#android.manifest_placeholders =

# (str) forces Android launch mode to be specified
#android.launch_mode = singleTop

# (bool) Indicate whether the game should screen lock be enabled
#android.wakelock = False

# (str) Android application meta-data to set (key=value format)
#android.meta_data =

# (list) Android library project to add (will be passed the --add-project option to ant/gradle)
#android.library_references =

# (list) verbose log level (0 = error only, 1 = info, 2 = debug (with command output))
p4a.branch = develop

# (str) python-for-android git url
#p4a.url =

# (str) python-for-android fork to use in case you have a custom one
#p4a.fork = kivy

# (str) python-for-android bootstrap to use. Will be uncommented if needed
p4a.bootstrap = sdl2

# (int) port number to specify an explicit port to pass to adb
#android.port = 5555

[buildozer]

# (int) Log level (0 = error only, 1 = info, 2 = debug (with command output))
log_level = 2

# (int) Display warning if buildozer is run as root (0 = False, 1 = True)
warn_on_root = 1

# (str) Path to build artifact storage, absolute or relative to spec file
# build_dir = ./.buildozer

# (str) Path to build output (i.e. .apk, .aab) storage
# bin_dir = ./bin

#    -----------------------------------------------------------------------------
#    List as sections
#
#    You can define custom sections in your buildozer.spec
#    each containing a set of key=value options.
#    -----------------------------------------------------------------------------