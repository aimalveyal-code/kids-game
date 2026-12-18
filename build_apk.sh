#!/bin/bash
# Сборка debug APK на Mac через Docker.
# Использование:  ./build_apk.sh
# Результат появится в папке bin/ (файл *.apk)

set -e

cd "$(dirname "$0")"

if ! command -v docker >/dev/null 2>&1; then
  echo "Docker не найден. Установите Docker Desktop: https://www.docker.com/products/docker-desktop/"
  exit 1
fi

if [ ! -f NotoNaskhArabic-Regular.ttf ]; then
  echo "Внимание: нет файла NotoNaskhArabic-Regular.ttf, пушту не будет отображаться."
fi

echo "Сборка APK (первый раз займёт 30–60 минут)..."

echo y | docker run -i --rm \
  --platform linux/amd64 \
  -v "$PWD":/home/user/hostcwd \
  -w /home/user/hostcwd \
  kivy/buildozer \
  buildozer -v android debug

echo ""
echo "Готово! APK находится здесь:"
ls -1 bin/*.apk
