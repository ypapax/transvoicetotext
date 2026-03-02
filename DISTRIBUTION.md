# Voice Transcription - План коммерческого распространения

## ✅ Что уже работает

- ✅ Запись через меню бар
- ✅ Транскрипция с моделью medium (высокое качество)
- ✅ Автоматическая вставка текста в курсор
- ✅ Логирование в ~/Library/Logs/VoiceTranscription/
- ✅ Настраиваемые hotkeys
- ✅ Подписанное .app приложение (работает без дубликатов)

## 📦 Сборка для распространения

### ⚠️ ВАЖНО: Два пути разработки

**Путь 1: Разработка и тестирование (ТЕКУЩИЙ МЕТОД)**
```bash
make run-menubar
```
- ✅ Hotkey работает (Option+→)
- ✅ Accessibility permissions работают
- ✅ Все функции доступны
- ❌ Нельзя распространять пользователям
- ❌ Требует установленного Python и зависимостей

**Путь 2: Коммерческое распространение (ТРЕБУЕТ DEVELOPER ID)**
```bash
make build-app  # Self-signed - HOTKEY НЕ РАБОТАЕТ
```
- ❌ Hotkey НЕ работает без Developer ID certificate
- ✅ Standalone .app bundle
- ✅ Не требует Python у пользователя
- ⚠️ Нужен Apple Developer Account ($99/год)

### Простая сборка (самоподписанная) - НЕ РЕКОМЕНДУЕТСЯ
```bash
make build-app
```

**Проблема**: Hotkey не будет работать из-за ограничений macOS на Accessibility для self-signed приложений.

Создаст подписанное приложение в `dist/Voice Transcription.app`, но **hotkey работать не будет**.

### ✅ Для App Store / Notarization (РЕКОМЕНДУЕТСЯ ДЛЯ ПРОДАЖИ)

Для продажи через App Store или notarization понадобится:

1. **Apple Developer Account** ($99/год)
   - Регистрация: https://developer.apple.com

2. **Developer Certificate**
   ```bash
   # После получения сертификата из Xcode:
   security find-identity -v -p codesigning
   # Найдите ваш "Developer ID Application" certificate
   ```

3. **Подписать с реальным сертификатом (с entitlements)**
   ```bash
   codesign --force --deep --sign "Developer ID Application: Your Name" \
     --entitlements entitlements.plist \
     --options runtime \
     "dist/Voice Transcription.app"
   ```

   После этого hotkey будет работать!

4. **Notarize для Gatekeeper**
   ```bash
   # Создать ZIP
   ditto -c -k --keepParent "dist/Voice Transcription.app" \
     "VoiceTranscription.zip"

   # Отправить на notarization
   xcrun notarytool submit VoiceTranscription.zip \
     --apple-id "your@email.com" \
     --password "app-specific-password" \
     --team-id "YOUR_TEAM_ID" \
     --wait

   # Прикрепить ticket
   xcrun stapler staple "dist/Voice Transcription.app"
   ```

5. **Создать DMG**
   ```bash
   make package  # Создаст DMG файл
   ```

## 🔐 Требования для пользователей

После установки пользователи должны:

1. **Разрешить Accessibility**
   - System Settings → Privacy & Security → Accessibility
   - Добавить "Voice Transcription"

2. **Разрешить Microphone**
   - System Settings → Privacy & Security → Microphone
   - Включить "Voice Transcription"

3. **При первом запуске** macOS покажет предупреждение
   - С notarization: "Open" сразу работает
   - Без notarization: нужно Right-click → Open

## 💰 Монетизация

### Варианты:

1. **Единовременная покупка** (рекомендуется для начала)
   - Цена: $19-49
   - Продажа через: Gumroad, Paddle, или свой сайт

2. **Подписка** (требует backend)
   - Ежемесячная: $4.99-9.99/мес
   - Годовая: $39-79/год

3. **Trial + Purchase**
   - 7-14 дней бесплатно
   - Потом покупка

### Текущая система лицензий

В коде уже есть `license_manager.py` с:
- Trial period (14 дней)
- Grandfather clause
- License key verification

## 📋 TODO для полноценного релиза

### Высокий приоритет:
- [ ] Добавить UI для ввода license key
- [ ] Создать онлайн систему генерации ключей
- [ ] Добавить проверку обновлений
- [ ] Создать landing page с информацией

### Средний приоритет:
- [ ] Добавить индикатор громкости при записи
- [ ] Настройки выбора модели (tiny/small/medium)
- [ ] Выбор языка транскрипции в UI
- [ ] Темная/светлая тема иконки

### Низкий приоритет:
- [ ] Статистика использования
- [ ] Экспорт истории транскрипций
- [ ] Интеграция с облачными сервисами

## 🐛 Известные ограничения

1. **⚠️ КРИТИЧНО: Hotkey не работает в self-signed .app bundle**
   - **Причина**: macOS не доверяет self-signed приложениям для Accessibility
   - **Решение 1** (рекомендуется для продажи): Подписать с Developer ID certificate ($99/год)
   - **Решение 2** (временное): Запускать через `make run-menubar` (Python script)
   - **Почему**: pynput показывает "This process is not trusted!" даже с entitlements
   - **Что нужно**: Apple Developer Account + Developer ID Application certificate

2. **Первая транскрипция долгая (2-3 сек)**
   - Модель загружается при первом использовании
   - Последующие быстрее

3. **Требует macOS 12.0+**
   - Из-за зависимостей Python 3.12

## 📊 Размер приложения

- Без упаковки: ~2.5GB (включает модель medium)
- С DMG компрессией: ~800MB-1GB
- Для уменьшения: можно использовать модель small (~400MB меньше)

## 🔗 Полезные ссылки

- PyInstaller docs: https://pyinstaller.org
- Apple Notarization: https://developer.apple.com/documentation/security/notarizing_macos_software_before_distribution
- Code Signing: https://developer.apple.com/support/code-signing/
