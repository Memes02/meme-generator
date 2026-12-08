import random
from datetime import datetime
from pathlib import Path

from pil_utils import BuildImage
from pydantic import Field

from meme_generator import (
    MemeArgsModel,
    MemeArgsType,
    ParserArg,
    ParserOption,
    add_meme,
)
from meme_generator.exception import MemeFeedback, TextOverLength

img_dir = Path(__file__).parent / "images"

DEFAULT_TEXT = "好女孩"

# 能画字的素材，1 基索引与 -n/--number 对齐（见 docs/adr/0002）。
# images/ 里还有 lastOrderOri*.png，是合成气泡之前的原图，不能直接当素材用，
# 所以这里显式列文件名，不用 glob 扫目录——否则 Ori 图会被当成一张可选素材。
IMAGE_FILES = ("lastOrderThink.png", "lastOrderThink2.png")
TOTAL_NUM = len(IMAGE_FILES)
help_text = f"图片编号，范围为 1~{TOTAL_NUM}，0 表示随机"

# 两张素材同为 1681x1681，气泡外接框分别是 (36, 40, 838, 616) 与 (34, 39, 836, 612)，
# tools/measure_bubble.py 的推荐范围分别是 (130, 105, 745, 505) 与 (125, 105, 745, 500)。
# 两者相差不到 5px，共用一组略内缩的手工值即可都落在气泡内。
TEXT_AREA = (120, 110, 740, 500)
# 气泡描边是棕色（两张分别是 #93674f、#9d604e），文字取同色系更深的一档，
# 看起来像气泡自带的字。
TEXT_FILL = "#5a3a1c"

# 字体用圆体（见 docs/adr/0005）：气泡是手绘的圆角描边，幼圆那种笔画末端带弧的
# 字放进去比默认黑体更像气泡自带的字。
# skia 只按**族名**去系统字体表里查，不认文件路径，所以这里列族名而不是字体文件：
# 「幼圆」是 Windows 自带（SIMYOU.TTF）的族名，后两个是 macOS 的叫法，
# 都不命中时退回 pil_utils 的默认黑体。
FONT_FAMILIES = ["幼圆", "YouYuan", "Yuanti SC", "STYuanti"]
# 幼圆只有 Regular，比要模仿的参考图细一截。用**同色描边**当假粗体：
# draw_text 的描边宽 = round(font_size * stroke_ratio)，0.03 在 140px 上约 4px，
# 落笔后字重接近参考图，笔画末端的圆弧也不会被描边改成方角。
FONT_STROKE_RATIO = 0.03


class Model(MemeArgsModel):
    number: int = Field(0, description=help_text)


args_type = MemeArgsType(
    args_model=Model,
    parser_options=[
        ParserOption(
            names=["-n", "--number"],
            args=[ParserArg(name="number", value="int")],
            help_text=help_text,
        ),
    ],
)


def last_order_think(images, texts: list[str], args: Model):
    text = texts[0]
    if args.number == 0:
        num = random.randint(1, TOTAL_NUM)
    elif 1 <= args.number <= TOTAL_NUM:
        num = args.number
    else:
        raise MemeFeedback(f"图片编号错误，请选择 1~{TOTAL_NUM}")

    frame = BuildImage.open(img_dir / IMAGE_FILES[num - 1])
    try:
        frame.draw_text(
            TEXT_AREA,
            text,
            min_fontsize=50,
            max_fontsize=140,
            allow_wrap=True,
            lines_align="center",
            fill=TEXT_FILL,
            font_families=FONT_FAMILIES,
            stroke_ratio=FONT_STROKE_RATIO,
            stroke_fill=TEXT_FILL,
        )
    except ValueError:
        raise TextOverLength(text)
    return frame.save_png()


add_meme(
    "last_order_think",
    last_order_think,
    min_texts=1,
    max_texts=1,
    default_texts=[DEFAULT_TEXT],
    args_type=args_type,
    keywords=["呆毛想", "小呆毛想"],
    tags={"米哈游", "小呆毛"},
    date_created=datetime(2026, 8, 23),
    date_modified=datetime(2026, 12, 7),
)
