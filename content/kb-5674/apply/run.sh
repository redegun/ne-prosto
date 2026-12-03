#!/usr/bin/env bash
# run.sh MODE "p2 p5"  — каждый пакет отдельным запуском и отдельным бэкапом; скрипт лежит вне webroot
py -X utf8 - <<'P'
import base64
p=open('payload.json','rb').read(); s=open('applier.php',encoding='utf-8').read().replace('__PAYLOAD__',base64.b64encode(p).decode()); open('run.php','w',encoding='utf-8',newline='\n').write(s)
P
cat run.php | ssh -o ClearAllForwardings=yes clou-server "ssh -i /root/.ssh/ne-prosto_publish -o IdentitiesOnly=yes -o BatchMode=yes -o ConnectTimeout=20 redegun@vh306.timeweb.ru 'umask 077; B=~/ne-prosto/_agent_archives/task5674-kb-20261203; cat > \$B/run.php; umask 022; for p in $2; do MODE=$1 PKGS=\$p /opt/php83/bin/php \$B/run.php || break; done; ls -la \$B; ls -la ~/ne-prosto/public_html/assets/neprosto/fonts 2>/dev/null'"
