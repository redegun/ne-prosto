<?php
define("MODX_API_MODE", true);
require "/home/r/redegun/ne-prosto/public_html/index.php";
$out = [];
foreach (["portfolio/presentation-slono", "portfolio/sajt-dlya-shkolyi-inostrannyix-yazyikov", "portfolio/logotip-dlya-geodezicheskojkompanii-arshin"] as $uri) {
  $r = $modx->getObject("modResource", ["uri" => $uri]);
  echo "=== {$r->id} $uri tpl={$r->template} title={$r->pagetitle} sha=", hash("sha256", $r->content), " imgs=", substr_count($r->content, "<img"), "\n";
  preg_match_all('/<img\b[^>]*>/', $r->content, $m); foreach ($m[0] as $i => $t) echo "  c$i ", $t, "\n";
  foreach ($r->getTemplateVars() as $tv) { $v = (string)$r->getTVValue($tv->name); if ($v !== "" && (strpos($v, ".jpg") !== false || strpos($v, ".png") !== false || $tv->type == "migx")) echo "  TV {$tv->id} {$tv->name} type={$tv->type}: ", mb_substr($v, 0, 1500), "\n"; }
}
$t = $modx->getObject("modTemplate", 12); echo "=== tpl12 sha=", hash("sha256", $t->content), "\n";
foreach (explode("\n", $t->content) as $i => $l) if (stripos($l, "<img") !== false || stripos($l, "tpl") !== false || stripos($l, "getImageList") !== false || stripos($l, "migx") !== false) echo $i + 1, ": ", trim($l), "\n";
foreach (["opinion__photo"] as $c) { $o = $modx->getObject("modChunk", ["name" => $c]); echo "=== chunk $c id={$o->id} sha=", hash("sha256", $o->snippet), "\n", $o->snippet, "\n"; }
$x = $modx->getObject("modTemplateVarResource", ["tmplvarid" => 15, "contentid" => 38]); echo "=== opinion38 sha=", hash("sha256", $x->value), "\n"; preg_match_all('/<a\b[^>]*>[^<]*<\/a>/u', $x->value, $m); print_r($m[0]);
