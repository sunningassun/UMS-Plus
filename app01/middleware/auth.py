# 中间件的编写，用于检测用户是否登录

from django.utils.deprecation import MiddlewareMixin
from django.shortcuts import HttpResponse,redirect

# 要在 setings.py 中 MIDDLEWARE 添加 'app01.middleware.auth.M1',

class AuthMiddleware(MiddlewareMixin):
    """中间件1"""

    def process_request(self,request):

        # 0.排除那些不需要登录就可以访问的页面
        # request.path_info 获取当前用户请求的URL
        if request.path_info in ['/login/','/register/','/image/code/','entry/']:
            return

        # 1.读取当前访问用户的session信息，如果能读到，说明已登录过，就继续向后走
        info_dict=request.session.get('info')
        # print(info_dict)
        # 如果方法中没有返回值（返回None）,继续向后走
        # 如果有返回值 HttpResponse,render,redirect
        if info_dict:
            return

        # 2.没有登录过,回到登录界面
        return redirect('/login/')

