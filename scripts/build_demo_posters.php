<?php
declare(strict_types=1);
if(PHP_SAPI!=='cli'){http_response_code(404);exit;}
require __DIR__.'/demo_data.php';
// Original geometric poster compositions. No remote assets or event advertising.
$font=dirname(__DIR__).'/assets/fonts/InterVariable.ttf';
$directory=dirname(__DIR__).'/assets/demo/posters';
if(!is_dir($directory))mkdir($directory,0755,true);
$palettes=[
 'violet'=>['#3d315d','#f2edff','#c5b6fa'], 'sage'=>['#dfece6','#30594e','#90b9a7'],
 'peach'=>['#f3e3d1','#74452f','#d8aa83'], 'blue'=>['#e0e8f7','#3c5688','#94acdb'],
 'lavender'=>['#eae5fa','#4a3b74','#b7a9e0'], 'rose'=>['#f5e0e8','#7d3e58','#d7a0b7'],
 'ink'=>['#242b43','#f0eee8','#83aaa7'],
];
function color(GdImage $image,string $hex): int { return imagecolorallocate($image,hexdec(substr($hex,1,2)),hexdec(substr($hex,3,2)),hexdec(substr($hex,5,2))); }
function label(GdImage $image,string $font,string $text,int $size,int $x,int $y,int $ink): void { imagettftext($image,$size,0,$x,$y,$ink,$font,$text); }
foreach(demo_events() as $index=>$event){
 [$key,$title,$owner,$org,$category,$offset,$time,$status,$venue,$description,$headline,$palette]=$event;
 $image=imagecreatetruecolor(1440,600);imageantialias($image,true);
 [$background,$foreground,$accent]=array_map(fn($value)=>color($image,$value),$palettes[$palette]);
 imagefill($image,0,0,$background);
 // Architectural circles, staggered strips and a ticket-like edge vary per event.
 if($index%3===0){for($r=380;$r>=100;$r-=70){imagesetthickness($image,3);imagearc($image,1240,260,$r,$r,0,355,$accent);}}
 elseif($index%3===1){for($i=0;$i<5;$i++)imagefilledrectangle($image,1070+$i*46,150+$i*35,1100+$i*46,440,$accent);}
 else {for($i=0;$i<5;$i++){imagefilledellipse($image,1120+($i%2)*110,150+$i*70,110,110,$accent);}}
 imagesetthickness($image,2);imageline($image,1025,98,1025,500,$accent);
 for($y=105;$y<500;$y+=22)imagefilledrectangle($image,1023,$y,1027,$y+8,$background);
 $brand='SESSIONSPOT / '.strtoupper($category);label($image,$font,$brand,16,360,160,$foreground);
 $lines=explode('\n',$headline);$size=50;
 foreach($lines as $line){while($size>30 && (imagettfbbox($size,0,$font,$line)[2]>720))--$size;}
 foreach($lines as $lineIndex=>$line)label($image,$font,$line,$size,360,250+$lineIndex*78,$foreground);
 // Titles stay readable in the short, wide poster viewport used by discovery.
 $titleSize=21;while(imagettfbbox($titleSize,0,$font,$title)[2]>720)--$titleSize;
 label($image,$font,$title,$titleSize,360,414,$foreground);
 label($image,$font,'FICTIONAL EDUCATIONAL DEMO / NOT A REAL EVENT',11,360,470,$foreground);
 label($image,$font,str_pad((string)($index+1),2,'0',STR_PAD_LEFT),26,1230,532,$foreground);
 imagepng($image,$directory.'/'.$key.'.png',9);imagedestroy($image);
}
echo count(demo_events())." original local PNG posters built.\n";
