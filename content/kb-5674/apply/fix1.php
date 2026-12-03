<?php
error_reporting(0); define('MODX_API_MODE',true); $root=getenv('HOME').'/ne-prosto/public_html/'; $B=getenv('HOME').'/ne-prosto/_agent_archives/task5674-kb-20261203/'; chdir($root); $_SERVER['HTTP_HOST']='ne-prosto.ru'; require 'index.php';
$p='assets/neprosto/design-20261018/site.css'; $s=file_get_contents($root.$p);
$a=".np-header__cta{min-height:44px;display:inline-flex;align-items:center}\n"; if(substr_count($s,$a)!==1){echo "css anchor\n";exit(1);}
copy($root.$p,$B.'site.css.before-fix1'); $s=str_replace($a,"",$s); 
$b="}\n@media(max-width:360px){.np-header{column-gap:6px}}"; if(substr_count($s,$b)!==1){echo "css anchor2\n";exit(1);}
$s=str_replace($b,"}\n@media(min-width:701px) and (max-width:1100px){.np-header__cta{min-height:44px;display:inline-flex;align-items:center}}\n@media(max-width:360px){.np-header{column-gap:6px}}",$s);
file_put_contents($root.$p.'.t',$s); chmod($root.$p.'.t',fileperms($root.$p)&0777); rename($root.$p.'.t',$root.$p);
foreach(['head','head_2019'] as $n){$c=$modx->getObject('modChunk',['name'=>$n]);$v=$c->get('snippet'); if(substr_count($v,'site.css?v=12')!==1){echo "ver $n\n";exit(1);} $c->set('snippet',str_replace('site.css?v=12','site.css?v=13',$v)); $c->save();}
$modx->cacheManager->refresh();
$o=[]; foreach([33,41,62,63,64,65,66,67,68,69] as $i){$r=$modx->getObject('modResource',$i);$c=preg_replace('~<!--.*?-->~s','',$r->getContent()); preg_match_all('~<img\b[^>]*\bsrc="([^"]+)"~',$c,$m); foreach($m[1] as $u){$f=$root.ltrim(preg_replace('~^https?://[^/]+~','',$u),'/'); $g=@getimagesize($f); if($g)$o[$u]=[$g[0],$g[1]];}}
echo json_encode($o);
