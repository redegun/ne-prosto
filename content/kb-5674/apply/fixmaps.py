import json, base64


def sm(where):
    return '[[pdoSitemap?\n    &showHidden=`1`\n    &parents=`0`\n    &where=`' + where + '`\n]]'


m = {
    'sitemap-studiya.xml': sm('[{"modResource.parent:IN":[9,10,14,29],"OR:modResource.id:IN":[1,7,9]},{"modResource.id:!=":29}]'),
}
php = r'''<?php
error_reporting(0); define('MODX_API_MODE',true); $root=getenv('HOME').'/ne-prosto/public_html/'; chdir($root); $_SERVER['HTTP_HOST']='ne-prosto.ru'; require 'index.php';
foreach(json_decode(base64_decode('%s'),true) as $u=>$c){$r=$modx->getObject('modResource',['uri'=>$u]); if(!$r){echo "нет $u\n";exit(1);} $r->setContent($c); echo $u,' ',$r->save()?'ok':'fail',"\n";}
$modx->cacheManager->refresh();'''
open('fixmaps.php', 'w', encoding='utf-8', newline='\n').write(php % base64.b64encode(json.dumps(m).encode()).decode())
