#!/bin/bash

# ==========================================
#   بناء لعبة باسم إلى ملف APK
# ==========================================

set -e

echo "🎮 جاري بناء لعبة باسم..."
echo "================================"

# التحقق من المتطلبات
check_requirements() {
    echo "📋 التحقق من المتطلبات..."
    
    # Python
    if ! command -v python3 &> /dev/null; then
        echo "❌ Python 3 غير مثبت!"
        exit 1
    fi
    echo "✓ Python 3: $(python3 --version)"
    
    # pip
    if ! python3 -m pip --version &> /dev/null; then
        echo "❌ pip غير مثبت!"
        exit 1
    fi
    echo "✓ pip: $(python3 -m pip --version)"
}

# تثبيت المتطلبات
install_requirements() {
    echo ""
    echo "📦 تثبيت المتطلبات..."
    
    pip3 install --user buildozer python-for-android cython pygame
    
    echo "✓ تم تثبيت المتطلبات!"
}

# بناء APK
build_apk() {
    echo ""
    echo "🔨 جاري بناء APK..."
    echo "================================"
    
    # تحديث buildozer
    buildozer android clean || true
    
    # بناء
    buildozer android debug
    
    echo ""
    echo "================================"
    echo "✅ تم بناء APK بنجاح!"
    echo ""
    echo "📁 موقع الملف:"
    ls -la bin/*.apk 2>/dev/null || echo "bin/*.apk"
}

# تشغيل البناء
main() {
    check_requirements
    
    read -p "هل تريد تثبيت المتطلبات الآن؟ (y/n): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        install_requirements
    fi
    
    build_apk
}

main "$@"
