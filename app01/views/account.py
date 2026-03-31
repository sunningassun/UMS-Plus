from django.utils import timezone
from django.shortcuts import render,redirect,HttpResponse
from app01 import models
from django import forms
from app01.utils.bootstrap import BootStrapForm
from app01.utils.encrypt import md5
from app01.utils.code import check_code

from app01.utils.form import UserModelFrom


# class LoginForm(forms.Form):
#     # 第一种方法
#     username=forms.CharField(
#         label="用户名",
#         widget=forms.TextInput(attrs={'class':'form-control'})
#     )
#     password=forms.CharField(
#         label="密码",
#         widget=forms.PasswordInput(attrs={'class':'form-control'})
#     )



# 获取客户端 IP 地址
def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip

# 获取 IP 地理位置信息
# def get_ip_location(ip):
#     url = f'https://ipapi.co/{ip}/json/'
#     try:
#         response = requests.get(url)
#         if response.status_code == 200:
#             return response.json()
#     except requests.RequestException:
#         pass
#     return None


# 第二种方法
class LoginForm(BootStrapForm):
    name = forms.CharField(
        label="用户名",
        widget=forms.TextInput,
        required=True
    )
    password = forms.CharField(
        label="密码",
        widget=forms.PasswordInput(render_value=True),
        required=True
    )

    code = forms.CharField(
        label="验证码",
        widget=forms.TextInput,
        required=True
    )

    def clean_password(self):
        pwd=self.cleaned_data.get('password')
        return md5(pwd)

def login(request):
    """登录"""
    if request.method=='GET':
        form = LoginForm()
        return render(request,'login.html',{'form':form})

    form=LoginForm(data=request.POST)
    if form.is_valid():
        user_input_code=form.cleaned_data.pop('code')
        code=request.session.get('image_code','')
        if code.upper() != user_input_code.upper():
            form.add_error('code', '验证码错误')
            return render(request, 'login.html', {'form': form})

        # 获取客户端 IP 地址
        client_ip = get_client_ip(request)
        # 获取 IP 地理位置信息
        # location = get_ip_location(client_ip)

        admin_object=models.Admin.objects.filter(**form.cleaned_data).first()
        user_object = models.UserInfo.objects.filter(**form.cleaned_data).first()
        if not (admin_object or user_object):
            form.add_error('password','用户名或密码错误')
            return render(request, 'login.html', {'form': form})



        models.IP.objects.create(
            ip_address=client_ip,
        )

        # 统计一定时间内的登录次数（例如，过去 24 小时）
        start_time = timezone.now() - timezone.timedelta(hours=24)
        login_count = models.IP.objects.filter(
            ip_address=client_ip,
            login_time__gte=start_time
        ).count()




        if admin_object:
            request.session['info']= {'id':admin_object.id,'name':admin_object.name}
            request.session.set_expiry(60*60*24*7)
            # 可以将登录次数传递到会话或其他地方
            request.session['login_count'] = login_count
            return redirect('/admin/list/')
        if user_object:
            request.session['info'] = {'id': user_object.id, 'name': user_object.name}
            request.session.set_expiry(60 * 60 * 24 * 7)
            request.session['login_count'] = login_count
            return redirect('/open/')


    return render(request,'login.html',{'form':form})


# 这个是写到内存里的
from io import BytesIO

def image_code(request):
    """生成图片验证码"""
    # 调用之前定义的check_code函数生成验证码图片和对应的字符串
    img, code_string = check_code()

    # 将验证码字符串存入session，用于后续表单提交时的验证
    request.session['image_code'] = code_string
    # 设置session的过期时间为60秒，即验证码1分钟内有效
    request.session.set_expiry(60)

    # 创建一个BytesIO对象，用于在内存中存储图片数据
    stream = BytesIO()
    # 将生成的图片保存到内存流中，格式为PNG
    img.save(stream, 'png')

    # 返回图片的二进制数据作为HTTP响应
    return HttpResponse(stream.getvalue())

def logout(request):
    """注销"""
    request.session.clear()
    return redirect('/login/')

def register(request):
    """注册"""
    if request.method == "GET":
        form=UserModelFrom()
        return render(request,"user_model_form_add.html",{'form':form})

    # 用户POST提交数据，数据校验
    form=UserModelFrom(data=request.POST)
    if form.is_valid():
        # 如果数据合法，保存到数据库
        form.save()
        return redirect('/user/list/')

    # 校验失败（在页面上显示错误信息）
    return render(request, "user_model_form_add.html", {'form': form})