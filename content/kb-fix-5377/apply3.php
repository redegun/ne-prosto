<?php
// task 5377 (3): alt в презентации «Слоно», школе языков, «Аршинъ», фото команды и автора отзыва; ссылка anglomania.ru. Dry-run по умолчанию, NP_APPLY=1 — применить.
define("MODX_API_MODE", true);
require "/home/r/redegun/ne-prosto/public_html/index.php";
$apply = getenv("NP_APPLY") === "1";
$bk = "/home/r/redegun/ne-prosto/_agent_archives/task5377/round3"; @mkdir($bk, 0700, true);
function g($c, $m) { if (!$c) { echo "GUARD FAIL: $m\n"; exit(1); } }
$S = "Слоно: "; $L = "Сайт школы иностранных языков: ";
$RES = [
 66 => ["e9ea9849e44f358239ec616609a2cc9612464612fea256a40b486bda10bc3ff7", [$S."обложка — слон на шаре с логотипом", $S."первый экран «Доставка с температурным режимом»", $S."страница «Мясные продукты»", $S."страница «Рыбные продукты»", $S."страница «Молочная продукция»", $S."страница «Кондитерские изделия»", $S."страница «Овощи и фрукты»", $S."страница «Цветы»", $S."блок «Наши рефрижераторы»", $S."страница «Контакты» с картой", $S."рефрижератор с логотипом, контурный рисунок"]],
 33 => ["8d37f1865e305e6bf6efbe9ae3fceb07e005b7cc9e9d59b2dec96206601368d1", [$L."главная на мониторе iMac", $L."страница «О школе»", $L."страница «Мероприятия»", $L."страница «Программы»", $L."страница «Акции и скидки»", $L."набор внутренних страниц", $L."страницы в перспективе", $L."внутренние страницы"]],
 41 => ["28397673df487d1ff2a0aff5a5fe48b7efa9b2404808840c77a6a9dc58f16073", ["«Аршинъ»: логотип и фирменный стиль геодезической компании"]],
];
$els = [];
foreach ($RES as $id => [$sha, $alts]) {
  $r = $modx->getObject("modResource", $id); $v = $r->content; g(hash("sha256", $v) === $sha, "res $id sha");
  $n = -1; $done = 0;
  $nv = preg_replace_callback('/<img\b[^>]*>/', function ($m) use (&$n, &$done, $alts) { $n++; g(isset($alts[$n]) && substr_count($m[0], 'alt=""') === 1, "img $n"); $done++; return str_replace('alt=""', 'alt="' . htmlspecialchars($alts[$n], ENT_QUOTES) . '"', $m[0]); }, $v);
  g($nv !== null && $done === count($alts), "res $id count $done");
  $els["res_$id"] = [$r, "content", $v, $nv];
}
// фото команды: alt = имя из соседнего about-team__name (шаблон 7 и чанк np_team)
foreach ([["modTemplate", 7, "content"], ["modChunk", ["name" => "np_team"], "snippet"]] as [$cls, $crit, $f]) {
  $o = $modx->getObject($cls, $crit); $v = $o->get($f); $k = 0;
  $nv = preg_replace_callback('/(<img [^>]*?)alt=""( class="about-team__img">\s*<div class="about-team__name">\s*([^<]+?)\s*<\/div>)/u', function ($m) use (&$k) { $k++; return $m[1] . 'alt="Фото: ' . htmlspecialchars(trim($m[3]), ENT_QUOTES) . '"' . $m[2]; }, $v);
  g($nv !== null && $k === 7, "$cls team imgs $k");
  $els["{$cls}_{$o->id}"] = [$o, $f, $v, $nv];
}
// автор отзыва: chunk opinion__photo — alt из ImagePlus, иначе подпись по умолчанию
$o = $modx->getObject("modChunk", ["name" => "opinion__photo"]); $v = $o->snippet;
g(hash("sha256", $v) === "d7c8779f025783de60fcf0aa2cb9aeb4ccfb077b1b94cc586cc1a6a8fe70f038", "opinion__photo sha");
$els["chunk_opinion__photo"] = [$o, "snippet", $v, str_replace('alt="[[+alt]]"', 'alt="[[+alt:default=`Фото автора отзыва`]]"', $v)];
// ссылка anglomania.ru (TV opinion у 38)
$x = $modx->getObject("modTemplateVarResource", ["tmplvarid" => 15, "contentid" => 38]);
g(hash("sha256", $x->value) === "f0fc4895f67b456dae2fcb5601091707cd7d411f2aa9f1219c00fad3cf570c1e" && substr_count($x->value, 'href="anglomania.ru"') === 1, "opinion38");
$tvNew = str_replace('href="anglomania.ru"', 'href="https://anglomania.ru/"', $x->value);
$ip = $modx->getObject("modTemplateVarResource", ["tmplvarid" => 14, "contentid" => 38]); g($ip, "imageplus38");
$ipd = json_decode($ip->value, true); g(is_array($ipd) && empty($ipd["altTag"]), "imageplus38 json");
$ipd["altTag"] = "Дарья Ваулина, директор школы английского языка «Англомания»";
$ipNew = json_encode($ipd, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_PRETTY_PRINT);
// поиск других ссылок на домены без схемы
foreach ($modx->getCollection("modResource", ["deleted" => 0]) as $r) if (preg_match_all('/href="(?!https?:|\/|#|mailto:|tel:|\[\[|javascript|\{)[^"]*\.(ru|com|рф|net|org|su)\/?"/iu', $r->content, $m)) echo "rel-domain res {$r->id}: ", implode(" ", $m[0]), "\n";
$q = $modx->newQuery("modTemplateVarResource"); $q->where(["value:LIKE" => '%href="%']);
foreach ($modx->getCollection("modTemplateVarResource", $q) as $y) if (preg_match_all('/href="(?!https?:|\/|#|mailto:|tel:|\[\[|javascript|\{)[^"]*\.(ru|com|рф|net|org|su)\/?"/iu', $y->value, $m)) echo "rel-domain TV{$y->tmplvarid} res{$y->contentid}: ", implode(" ", $m[0]), "\n";
foreach ($els as $k => [$o, $f, $b, $a]) echo "$k: ", strlen($b), " -> ", strlen($a), "\n";
echo "guards ok\n";
if (!$apply) { echo "dry run\n"; exit(0); }
$before = ["tv15_res38" => $x->value, "tv14_res38" => $ip->value];
foreach ($els as $k => [$o, $f, $b, $a]) { $before[$k] = $b; file_put_contents("$bk/$k.before.txt", $b); }
file_put_contents("$bk/before.json", json_encode($before, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT));
foreach ($els as $k => [$o, $f, $b, $a]) { $o->set($f, $a); g($o->save(), "save $k"); }
$tv = $modx->getObject("modTemplateVar", 15); $tv->setValue(38, $tvNew); g($tv->save(), "tv15 res38");
$tv14 = $modx->getObject("modTemplateVar", 14); $tv14->setValue(38, $ipNew); g($tv14->save(), "tv14 res38");
$modx->cacheManager->refresh();
foreach ($els as $k => [$o, $f, $b, $a]) { $y = $modx->getObject(get_class($o), $o->id); $v = $y->get($f); file_put_contents("$bk/$k.after.txt", $v); echo "$k readback ", $v === $a ? "OK" : "DIFF", "\n"; }
$y = $modx->getObject("modTemplateVarResource", ["tmplvarid" => 15, "contentid" => 38]); echo "tv15 res38 ", strpos($y->value, 'href="https://anglomania.ru/"') !== false ? "OK" : "FAIL", "\n";
