#!/system/bin/sh
# Apollo's PMI8998 latches both rear torch currents when switch_0 turns on.
leds=/sys/class/leds
switch=$leds/led:switch_0/brightness
torch0=$leds/led:torch_0
torch1=$leds/led:torch_1

off() {
    echo 0 > "$switch" || return 1
    echo 0 > "$torch0/brightness" || return 1
    echo 0 > "$torch1/brightness"
}

case "$1" in
    on)
        # Start with the switch open, including after a recovery UI restart.
        echo 0 > "$switch" || exit 1
        for torch in "$torch0" "$torch1"; do
            # Software strobe and the operating current (mA) from the Apollo DT.
            if [ -e "$torch/strobe" ]; then
                echo 0 > "$torch/strobe" || { off; exit 1; }
            fi
            echo 120 > "$torch/brightness" || { off; exit 1; }
        done
        echo 1 > "$switch" || { off; exit 1; }
        ;;
    off) off ;;
    *) exit 2 ;;
esac
