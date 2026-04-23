#!/bin/bash
echo "Installing ClickFree AI..."
APP="/Applications/ClickFree AI.app"
if [ -d "$APP" ]; then
    xattr -cr "$APP"
    echo "ClickFree AI installed successfully!"
    open "$APP"
else
    echo "Please drag ClickFree AI to Applications first, then run this script."
fi
