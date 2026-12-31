# Testes

Um servidor de verdade no Mac e um cliente de verdade, sem tela, em outra máquina Linux.
O servidor só escuta em `127.0.0.1`, e o cliente chega nele por um túnel ssh.

```sh
tools/teste/servidor.sh dist/engrenagem-server-<versão>.zip   # deixe rodando em outro terminal
tools/teste/cliente.sh abrir dist/engrenagem-<versão>.mrpack
tools/teste/rcon.py "list" "gamemode creative Tester"
tools/teste/cliente.sh print /tmp/tela.png
tools/teste/cliente.sh tecla e
tools/teste/cliente.sh mouse 424 561
tools/teste/cliente.sh reabrir
```

No fim:

```sh
tools/teste/cliente.sh fechar
tools/teste/rcon.py stop
rm -rf ~/modpacks/.test-servidor
```

- O servidor sobe em uns 25 s e o cliente entra em uns 15 a 30 s [observed].
- A máquina do cliente precisa de `Xvfb`, `xdotool`, `scrot` e `uvx`. Diga qual é com `VM=` ou, de uma vez, `git config engrenagem.vm <nome no ssh>`.
- O cliente usa prioridade baixa e 5 núcleos, e o `fechar` só mata o Java da pasta de teste.
- O jogador de teste entra sem conta original. Conta original e whitelist só dão para testar no servidor real.
- Para medir FPS, ligue o contador do Sodium Extra em `config/sodium-extra-options.json`, desligue o vsync e compare as duas versões no mesmo ponto do mesmo mundo.
- Para testar atualização, suba a versão antiga, ponha itens em baús, pare, aplique o zip e suba de novo.
