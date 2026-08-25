# لعبة باسم - Hide & Seek 🎮

<div dir="rtl">

## نظرة عامة

لعبة "باسم" هي لعبة مختبئ وباحث متعددة اللاعبين للموبايل بنظام Android، مع دعم اللعب عبر الشبكة المحلية (LAN).

## المميزات

### القائمة الرئيسية
- **بدء اللعب**: العب ضد الذكاء الاصطناعي
- **إنشاء غرفة**: أنشئ غرفة وادعُ друГИ اللاعبين للانضمام
- **الانضمام للغرفة**: انضم لغرفة موجودة عبر IP
- **الإعدادات**: Customize all game settings

### الإعدادات
- عدد اللاعبين (1-8)
- نوع الدور: مختبئ، باحث، أو مختلط
- وقت المختبئ (25 ثانية - 3 دقائق)
- وقت الباحث (1-10 دقائق)
- نوع الخريطة: غابة، مدينة، مستودع، حديقة حيوان، قرية، ملاهي، مزرعة
- مستوى الخصم: سهل، متوسط، صعب، خبير
- اسم اللاعب (3-8 أحرف، عربي/إنجليزي/أرقام)

### أزرار التحكم (للجوال)
- **عصا التحكم**: joystick على اليسار للتحكم بالحركة
- **↑**: قفز عالي
- **R**: ركض
- **W**: مشي
- **+/-**: تكبير/تصغير الحجم (50%-150%)
- **C**: تلوين الجسم
- **P**: الوضعيات
- **B**: الاندماج مع البيئة
- **S**: إطلاق النار (للباحث فقط)
- **||**: إيقاف مؤقت

### مؤشر التصويب
- متوهج ومتحرك
- ثابت في منتصف الشاشة
- أمام اللاعب وليس فوقه
- يتمدد عند الحركة

## التصدير إلى APK

### المتطلبات
1. Python 3.8+
2. Android SDK و NDK
3. Java JDK 11+

### الخطوات

#### 1. تثبيت المتطلبات
```bash
# Ubuntu/Debian
sudo apt-get install python3-pip zlib1g-dev openjdk-11-jdk
sudo apt-get install android-sdk android-ndk

# أو استخدم Termux على الجوال
pkg install python python-pip termux-api
pip install buildozer python-for-android
```

#### 2. تصدير اللعبة
```bash
# بعد تثبيت جميع المتطلبات
cd /path/to/game
buildozer android debug
```

#### 3. ملف APK
سيتم إنشاء الملف في:
```
bin/basan-1.0-arm64-v8a_armeabi-v7a-debug.apk
```

### التصدير على الجوال (Termux)
```bash
# تثبيت Termux من F-Droid
# ثم:
pkg update && pkg upgrade
pkg install python git

# استنساخ اللعبة
git clone https://github.com/caser89/bvb.git
cd bvb/game

# تثبيت buildozer
pip install buildozer python-for-android cython

# بناء APK
buildozer android debug
```

## هيكل المشروع
```
game/
├── main.py          # الكود الرئيسي
├── buildozer.spec   # إعدادات البناء
├── icon.png         # أيقونة اللعبة
└── dist/            # ملفات التصدير
```

## الشبكة المحلية (LAN)
- لا تحتاج إنترنت
- الاتصال عبر WiFi
- عرض اسماء اللاعبين
- غرفة خاصة لكل لاعب

## ملاحظات تقنية
- المحرك: Pygame
- حجم الشاشة: 1280x720 (أفقي)
- وضع ملء الشاشة
- دعم اللمس متعدد
- أداء محسن للجوال

## المشغل واللاعبون
- الكاميرا: منظور الشخص الثالث
- المختبئ يمكنه الاختباء والتصغير
- الباحث يحمل شودجن بـ 30 طلقة
- الموسيقى والأصوات قابلة للتخصيص

</div>

## English

**Basan - Hide & Seek Game**

A multiplayer hide and seek game for Android with LAN support.

### Features
- 4-8 players
- 7 different maps
- Customizable roles, timers, difficulty
- LAN multiplayer (no internet needed)
- Arabic UI
- Touch controls optimized for mobile

### Build APK
```bash
pip install buildozer
buildozer android debug
```
