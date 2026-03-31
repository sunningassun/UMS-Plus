import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
from io import BytesIO
from django.http import HttpResponse


def check_code(width=120, height=50, char_length=5, font_size=28):
    code = []
    img = Image.new(mode='RGB', size=(width, height), color=(255, 255, 255))
    draw = ImageDraw.Draw(img, mode='RGB')

    def rndChar():
        """生成随机字符（数字和字母混合）"""
        if random.randint(0, 1):
            return chr(random.randint(65, 90))  # A-Z
        else:
            return chr(random.randint(48, 57))  # 0-9

    def rndColor():
        """生成随机颜色"""
        return (random.randint(0, 255), random.randint(10, 255), random.randint(64, 255))

    # 字体处理 - 尝试多种字体方案
    font = None
    font_files = [
        'Monaco.ttf',
        'Arial.ttf',
        'arial.ttf',
        'DejaVuSans.ttf',
        'msyh.ttc',  # 微软雅黑
    ]

    for font_file in font_files:
        try:
            # 尝试当前目录
            if os.path.exists(font_file):
                font = ImageFont.truetype(font_file, font_size)
                break
            # 尝试系统字体路径
            else:
                font = ImageFont.truetype(font_file, font_size)
                break
        except:
            continue

    # 如果所有字体文件都失败，使用默认字体
    if font is None:
        try:
            font = ImageFont.load_default()
        except:
            # 最后的备选方案
            font = None

    # 写文字 - 改进位置计算
    for i in range(char_length):
        char = rndChar()
        code.append(char)

        # 计算字符位置，确保不超出边界
        char_width = width // char_length
        x = i * char_width + random.randint(3, 8)  # 添加随机偏移避免太整齐
        y = random.randint(5, 15)  # 垂直位置随机

        # 绘制文字
        if font:
            draw.text((x, y), char, font=font, fill=rndColor())
        else:
            # 如果没有字体，使用简单绘制
            draw.text((x, y), char, fill=rndColor())

    # 写干扰点
    for i in range(40):
        x = random.randint(0, width)
        y = random.randint(0, height)
        draw.point((x, y), fill=rndColor())

    # 写干扰圆圈
    for i in range(20):
        x = random.randint(0, width - 10)
        y = random.randint(0, height - 10)
        draw.arc((x, y, x + 4, y + 4), 0, 360, fill=rndColor())

    # 画干扰线
    for i in range(3):
        x1 = random.randint(0, width // 2)
        y1 = random.randint(0, height)
        x2 = random.randint(width // 2, width)
        y2 = random.randint(0, height)
        draw.line((x1, y1, x2, y2), fill=rndColor(), width=1)

    # 应用滤镜增强效果
    img = img.filter(ImageFilter.EDGE_ENHANCE_MORE)

    return img, ''.join(code)


def image_code(request):
    """生成图片验证码"""
    try:
        # 调用check_code函数生成验证码图片和对应的字符串
        img, code_string = check_code()

        # 将验证码字符串存入session，用于后续验证
        request.session['image_code'] = code_string
        # 设置session的过期时间为60秒
        request.session.set_expiry(60)

        # 创建内存流保存图片
        stream = BytesIO()
        img.save(stream, 'png')
        stream.seek(0)

        # 返回图片响应，设置正确的content-type
        response = HttpResponse(stream.getvalue(), content_type='image/png')
        # 添加缓存控制头，确保每次都是新图片
        response['Cache-Control'] = 'no-cache, no-store, must-revalidate'
        response['Pragma'] = 'no-cache'
        response['Expires'] = '0'

        return response

    except Exception as e:
        # 错误处理：返回一个简单的错误图片或默认图片
        error_img = Image.new('RGB', (120, 50), color='white')
        draw = ImageDraw.Draw(error_img)
        draw.text((10, 10), "ERROR", fill='red')

        stream = BytesIO()
        error_img.save(stream, 'png')
        stream.seek(0)

        return HttpResponse(stream.getvalue(), content_type='image/png')