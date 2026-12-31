#!/bin/bash
# cliente de teste sem tela em outra maquina Linux, ligado no servidor.sh por um tunel ssh
# uso: cliente.sh abrir <mrpack> | reabrir | print <saida.png> | tecla <tecla> | mouse <x> <y> | clique <x> <y> [botao] | fechar
set -euo pipefail
VM=${VM:-$(git config engrenagem.vm || true)}
[ -n "$VM" ] || { echo "diga a maquina Linux: VM=nome ou git config engrenagem.vm nome"; exit 1; }
AQUI=$(cd "$(dirname "$0")" && pwd)
TUNEL='ssh -f -N -R 127.0.0.1:25599:127.0.0.1:25599'
vm() { ssh -o BatchMode=yes "$VM" "$@"; }
# so mata o java que roda dentro da pasta de teste: a VM tem outros servicos
MATA='for p in $(pgrep java); do [ "$(readlink /proc/$p/cwd)" = "$HOME/.cache/mc-test/game" ] && kill $p; done; true'
XDO='export DISPLAY=:77; W=$(xdotool search --name Minecraft | tail -1)'
abre() {
  pgrep -f "$TUNEL" > /dev/null || $TUNEL "$VM"
  vm 'cd ~/.cache/mc-test && (setsid ./run.sh > client.log 2>&1 < /dev/null &)'
}
case "$1" in
  abrir)
    vm '[ ! -e ~/.cache/mc-test ] && mkdir -p ~/.cache/mc-test' || { echo "ja existe um teste na VM, rode fechar"; exit 1; }
    scp -q "$2" "$AQUI/../install-mrpack.py" "$VM:.cache/mc-test/"
    vm "cd ~/.cache/mc-test && python3 -I install-mrpack.py '$(basename "$2")' game | tail -1
        sed -i 's/^renderDistance:.*/renderDistance:5/' game/config/yosbr/options.txt
        cat > run.sh && chmod +x run.sh" <<'R'
#!/bin/bash
cd ~/.cache/mc-test
[ -e /tmp/.X11-unix/X77 ] || (setsid Xvfb :77 -screen 0 1280x720x24 +extension GLX > /dev/null 2>&1 &)
sleep 1
export DISPLAY=:77 LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=4 ALSOFT_DRIVERS=null
exec nice -n 19 taskset -c 11-15 uvx portablemc --main-dir ~/.cache/mc-test/main --output machine \
  start fabric:1.20.1:0.19.5 --mc-dir ~/.cache/mc-test/game --username Tester \
  --resolution 1280x720 --jvm-arg=-Xmx3G --join-server 127.0.0.1 --join-server-port 25599
R
    abre ;;
  reabrir) vm "$MATA; sleep 2"; abre ;;
  print) vm 'export DISPLAY=:77; scrot -o /tmp/mc-test.png && cat /tmp/mc-test.png && rm /tmp/mc-test.png' > "$2" ;;
  tecla) vm "$XDO; xdotool key --window \$W '$2'" ;;
  mouse) vm "export DISPLAY=:77; xdotool mousemove $2 $3" ;;
  clique) vm "export DISPLAY=:77; xdotool mousemove $2 $3; sleep .2; xdotool click ${4:-1}" ;;
  fechar)
    vm "$MATA; pkill -f '[X]vfb :77'; sleep 2; rm -rf ~/.cache/mc-test"
    pkill -f "$TUNEL" || true ;;
  *) sed -n 3p "$0"; exit 1 ;;
esac
