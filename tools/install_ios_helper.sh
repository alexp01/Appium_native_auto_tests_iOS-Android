#!/bin/bash
# Builds Appium's helper app (WebDriverAgent), signs it and installs it on a connected iPhone.
# Run it once per iPhone, and again when its signature expires: after 7 days with a free Apple account.
# Usage: IOS_UDID=... IOS_TEAM_ID=... tools/install_ios_helper.sh
set -euo pipefail
: "${IOS_UDID:?Set IOS_UDID to the iPhone, see: xcrun xctrace list devices}"
: "${IOS_TEAM_ID:?Set IOS_TEAM_ID to your Apple developer team ID}"
id="wda.$(echo "$IOS_TEAM_ID" | tr '[:upper:]' '[:lower:]').runner"   # must match config.py
project="$HOME/.appium/node_modules/appium-xcuitest-driver/node_modules/appium-webdriveragent/WebDriverAgent.xcodeproj"
build="${WDA_BUILD_DIR:-$HOME/Library/Caches/dailymotion-tests-wda}"
mkdir -p "$build"

echo "Building (log: $build/build.log)"
xcodebuild build-for-testing -project "$project" -scheme WebDriverAgentRunner -destination "id=$IOS_UDID" \
  -derivedDataPath "$build" -allowProvisioningUpdates -allowProvisioningDeviceRegistration \
  DEVELOPMENT_TEAM="$IOS_TEAM_ID" CODE_SIGN_STYLE=Automatic CODE_SIGN_IDENTITY="Apple Development" \
  PRODUCT_BUNDLE_IDENTIFIER="$id" COMPILER_INDEX_STORE_ENABLE=NO > "$build/build.log" 2>&1 \
  || { grep -E "error:" "$build/build.log" | grep -v "error:nil" | tail -5; exit 1; }

# Without these copies the helper uses the phone's own test libraries, so it can start without Xcode.
app="$build/WebDriverAgentRunner-Runner.app"
rm -rf "$app"
cp -R "$build/Build/Products/Debug-iphoneos/WebDriverAgentRunner-Runner.app" "$app"
rm -rf "$app"/Frameworks/XC*.framework "$app"/Frameworks/Testing.framework "$app"/Frameworks/libXCTestSwiftSupport.dylib
identity=$(codesign -dvv "$app" 2>&1 | sed -n 's/^Authority=\(Apple Development.*\)/\1/p' | head -1)
codesign --force --sign "$identity" --preserve-metadata=identifier,entitlements "$app"

xcrun devicectl device install app --device "$IOS_UDID" "$app" > /dev/null
if xcrun devicectl device process launch --device "$IOS_UDID" "$id.xctrunner" > "$build/launch.log" 2>&1; then
  echo "Installed and trusted."
else
  grep -q "explicitly trusted" "$build/launch.log" || { cat "$build/launch.log"; exit 1; }
  echo "Installed. Now trust it on the iPhone: Settings > General > VPN & Device Management > your account."
fi
