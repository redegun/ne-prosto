<?php
/* kb #5674/#5675: правки ne-prosto.ru пакетами. MODE=dry|apply|revert, PKGS=p2,p5… Запуск: php < файл, в webroot ничего не кладётся. */
error_reporting(E_ALL & ~E_DEPRECATED & ~E_NOTICE & ~E_WARNING); ini_set('display_errors','stderr');
$root=getenv('HOME').'/ne-prosto/public_html/'; $B=getenv('HOME').'/ne-prosto/_agent_archives/task5674-kb-20261203/';
define('MODX_API_MODE',true); $_SERVER['HTTP_HOST']='ne-prosto.ru'; chdir($root); require $root.'index.php';
$modx->setLogTarget('FILE');
$mode=getenv('MODE')?:'dry'; $pk=array_filter(explode(',',(string)getenv('PKGS')));
$P=json_decode(base64_decode('__PAYLOAD__'),true); if(!$P){fwrite(STDERR,"payload\n");exit(2);}
function bad($m){echo "СТОП: $m\n";exit(1);}
$rev=$mode==='revert'; $objs=[];$vals=[];$orig=[];$new=[];$bak=['ops'=>[],'files'=>[]];
function el($modx,$k,$key){ switch($k){case 'chunk':return $modx->getObject('modChunk',['name'=>$key]);case 'snippet':return $modx->getObject('modSnippet',['name'=>$key]);case 'tpl':return $modx->getObject('modTemplate',(int)$key);case 'res':return $modx->getObject('modResource',(int)$key);} }
function fld($k){return ['chunk'=>'snippet','snippet'=>'snippet','tpl'=>'content','res'=>'content'][$k];}
$tvid=[]; foreach($modx->getIterator('modTemplateVar') as $t)$tvid[$t->get('name')]=$t->get('id');
function tvget($modx,$tv,$id){$o=$modx->getObject('modTemplateVarResource',['tmplvarid'=>$tv,'contentid'=>$id]);return $o?(string)$o->get('value'):'';}
function tvset($modx,$tv,$id,$v){$o=$modx->getObject('modTemplateVarResource',['tmplvarid'=>$tv,'contentid'=>$id]); if(!$o){ if($v==='')return true; $o=$modx->newObject('modTemplateVarResource');$o->set('tmplvarid',$tv);$o->set('contentid',$id);} $o->set('value',$v);return $o->save();}
$todo=[];
$list=$P['ops']; if($rev)$list=array_reverse($list);
foreach($list as $o){ if(!in_array($o['pkg'],$pk,true))continue; $id=$o['kind'].':'.$o['key'];
 if($o['op']==='replace'||$o['op']==='set'){ if(!isset($objs[$id])){ $x=el($modx,$o['kind'],$o['key']); if(!$x)bad("нет $id"); $objs[$id]=[$x,fld($o['kind'])]; $vals[$id]=$orig[$id]=(string)$x->get(fld($o['kind'])); }
  $v=$vals[$id];
  if($o['op']==='replace'){ $f=$rev?$o['repl']:$o['find']; $r=$rev?$o['find']:$o['repl']; $n=substr_count($v,$f); if($n!==(int)$o['count'])bad("$id: найдено $n, нужно {$o['count']}: ".mb_substr($f,0,70)); $vals[$id]=str_replace($f,$r,$v); }
  else { $f=$rev?$o['value']:$o['before']; $r=$rev?$o['before']:$o['value']; if($v!==$f)bad("$id: содержимое изменилось"); $vals[$id]=$r; } }
 elseif($o['op']==='snippet'||$o['op']==='newchunk'||$o['op']==='newres'){ $todo[]=$o; if($o['op']==='newres'&&empty($bak['r27'])){ $bak['r27']=$modx->getObject('modResource',27)->getContent(); $bak['robots']=file_get_contents($root.'robots.txt'); } }
 elseif($o['op']==='meta'){ $x=el($modx,'res',$o['key']); if(!$x)bad($id); $t=tvget($modx,$tvid['titl'],(int)$o['key']); $de=(string)$x->get('description');
   $ft=$rev?$o['titl']:$o['titl_before'];$fd=$rev?$o['desc']:$o['desc_before']; if($t!==$ft)bad("$id titl: $t"); if($de!==$fd)bad("$id desc: $de"); $todo[]=$o; $bak['ops'][]=['meta',$o['key'],$t,$de,$x->get('editedon')]; }
 elseif($o['op']==='tv'){ $t=tvget($modx,$tvid[$o['tv']],(int)$o['key']); if($t!==($rev?$o['value']:$o['before']))bad("$id tv"); $todo[]=$o; $bak['ops'][]=['tv',$o['key'],$o['tv'],$t]; }
}
$fv=[];$fo=[];
foreach($P['files'] as $f){ if(!in_array($f['pkg'],$pk,true))continue; $p=$f['path']; if(strpos($p,'..')!==false)bad($p);
 if($f['op']==='put'){ $new[$p]=base64_decode($f['b64']); if(is_file($root.$p)&&!$rev&&file_get_contents($root.$p)!==$new[$p])bad("файл уже есть: $p"); continue; }
 if(!isset($fv[$p])){ if(!is_file($root.$p))bad("нет $p"); $fv[$p]=$fo[$p]=file_get_contents($root.$p); }
 if($f['op']==='append'){ if($rev){ if(substr_count($fv[$p],$f['text'])!==1)bad("$p: блок не найден"); $fv[$p]=str_replace($f['text'],'',$fv[$p]); } else { if(strpos($fv[$p],trim(strtok(ltrim($f['text']),"\n")))!==false)bad("$p: блок уже есть"); $fv[$p].=$f['text']; } }
 if($f['op']==='text'){ $a=$rev?$f['repl']:$f['find'];$b=$rev?$f['find']:$f['repl']; $n=substr_count($fv[$p],$a); if($n!==1)bad("$p: найдено $n: ".substr($a,0,60)); $fv[$p]=str_replace($a,$b,$fv[$p]); } }
foreach($objs as $id=>$z)$bak['ops'][]=['el',$id,$orig[$id]]; foreach($fo as $p=>$c)$bak['files'][$p]=base64_encode($c);
echo "$mode ".implode(',',$pk).": элементов ".count($objs).", прочих действий ".count($todo).", файлов ".count($fv)."+".count($new)."\n";
if($mode==='dry')exit(0);
@mkdir($B,0700,true); $bf=$B.implode('-',$pk).'-'.$mode.'-'.date('His').'.json'; file_put_contents($bf,json_encode($bak,JSON_UNESCAPED_UNICODE)); chmod($bf,0600); if(filesize($bf)<30)bad('бэкап пуст'); echo "бэкап $bf ".filesize($bf)."\n";
foreach($new as $p=>$c){ if($rev){continue;} @mkdir(dirname($root.$p),0755,true); if(file_put_contents($root.$p,$c)!==strlen($c))bad("запись $p"); chmod($root.$p,0644); }
foreach($fv as $p=>$c){ $m=fileperms($root.$p)&0777; $t=$root.$p.'.tmp'.getmypid(); if(file_put_contents($t,$c)!==strlen($c))bad("запись $p"); chmod($t,$m); rename($t,$root.$p); }
foreach($objs as $id=>$z){ if($vals[$id]===$orig[$id])continue; $z[0]->set($z[1],$vals[$id]); if(!$z[0]->save())bad("сохранение $id"); }
$created=[];
foreach($todo as $o){
 if($o['op']==='snippet'){ $x=el($modx,'snippet',$o['key']); if($rev){ if($x)$x->remove(); continue; } if($x)bad('сниппет уже есть'); $x=$modx->newObject('modSnippet'); $x->fromArray(['name'=>$o['key'],'description'=>$o['desc'],'snippet'=>$o['value']]); if(!$x->save())bad('сниппет'); }
 if($o['op']==='newchunk'){ $x=el($modx,'chunk',$o['key']); if($rev){ if($x)$x->remove(); continue; } if($x)bad('чанк уже есть'); $x=$modx->newObject('modChunk'); $x->fromArray(['name'=>$o['key'],'description'=>$o['desc'],'snippet'=>$o['value']]); if(!$x->save())bad('чанк'); }
 if($o['op']==='newres'){ $x=$modx->getObject('modResource',['uri'=>$o['key']]); if($rev){ if($x){$x->set('published',0);$x->set('deleted',1);$x->save();} continue; } if($x)bad('ресурс уже есть '.$o['key']); $x=$modx->newObject('modDocument'); $x->fromArray(['pagetitle'=>$o['title'],'alias'=>$o['key'],'uri'=>$o['key'],'uri_override'=>1,'published'=>1,'publishedon'=>time(),'createdon'=>time(),'hidemenu'=>1,'searchable'=>1,'cacheable'=>1,'content_type'=>2,'contentType'=>'text/xml','type'=>'document','class_key'=>'modDocument','template'=>0,'richtext'=>0,'parent'=>0,'context_key'=>'web','content_dispo'=>0,'menuindex'=>50]); $x->setContent($o['value']); if(!$x->save())bad('ресурс'); $created[$x->get('id')]=$x->get('uri'); }
 if($o['op']==='meta'){ $x=el($modx,'res',$o['key']); $x->set('description',$rev?$o['desc_before']:$o['desc']); if(!$rev)$x->set('editedon',time()); if(!$x->save())bad('meta '.$o['key']); if(!tvset($modx,$tvid['titl'],(int)$o['key'],$rev?$o['titl_before']:$o['titl']))bad('titl '.$o['key']); }
 if($o['op']==='tv'){ if(!tvset($modx,$tvid[$o['tv']],(int)$o['key'],$rev?$o['before']:$o['value']))bad('tv'); }
}
if($created){ $r=$modx->getObject('modResource',27); $c=$r->getContent(); if(preg_match('~&resources=`([^`]+)`~',$c,$m)){ $r->setContent(str_replace($m[0],'&resources=`'.$m[1].',-'.implode(',-',array_keys($created)).'`',$c)); $r->save(); echo 'sitemap.xml: '.$r->getContent()."\n"; }
  $rb=file_get_contents($root.'robots.txt'); file_put_contents($B.'robots.txt.before',$rb); $add=''; foreach($created as $u)$add.="Sitemap: https://ne-prosto.ru/$u\r\n"; file_put_contents($root.'robots.txt',rtrim($rb)."\r\n".$add); echo json_encode($created)."\n"; }
foreach($objs as $id=>$z){ [$k,$key]=explode(':',$id,2); $x=el($modx,$k,$key); $g=(string)$x->get($z[1]); if($g!==$vals[$id]&&rtrim($g)!==rtrim($vals[$id]))bad("после записи отличается $id"); }
$modx->cacheManager->refresh(); echo "кэш сброшен, проверка чтением пройдена\n";
