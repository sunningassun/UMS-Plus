from django.shortcuts import render,redirect
from app01 import models
from app01.utils.form import UserModelFrom

def user_list(request):
    """用户管理"""

    data_dict={}
    search_data=request.GET.get('q','')
    if search_data:
        data_dict={'name__contains':search_data}

    from app01.utils.pagination import Pagination

    # res=models.UserInfo.objects.filter(**data_dict)

    # 单条件搜索
    # q=models.UserInfo.objects.filter(depart=1)
    # 多条件搜索（用字典）
    # xx={'name':'***','depart':'***'}
    # q=models.UserInfo.objects.filter(**xx)

    # 以下都可用于字典
    # 对于数字
    # .filter(password=12)      # 等于12
    # .filter(password_gt=12)   # 大于12
    # .filter(password_gte=12)  # 大于等于12
    # .filter(password_lt=12)   # 小于12
    # .filter(password_lte=12)  # 小于等于12

    # 对于字符
    # .filter(name__startswith='xxx')  # 以 ‘xxx’ 开头
    # .filter(name__endswith='xxx')    # 以 ‘xxx’ 结尾
    # .filter(name__contains='xxx')    # 包含‘xxx’

    # queryset=models.UserInfo.objects.all()
    queryset=models.UserInfo.objects.filter(**data_dict)

    page_object=Pagination(request,queryset)
    page_queryset=page_object.page_queryset
    page_string=page_object.html()

    # for obj in queryset:
    #     print(obj.create_time.strftime("%Y-%m-%d"))  # .strftime("%Y-%m-%d")将datetime转为字符串
    #     obj.get_gender_display()  # get_字段名称_display()根据内容调用gender_choice对应的值
    #     # xx=models.Department.objects.filter(id=obj.depart_id).first()
    #     # xx.title
    #     obj.depart  # 根据id自动去关联的表中获取那一行数据depart对象
    #     obj.depart.title  # 获取到第一个表中的title值

    context={'search_data':search_data,

             'queryset': page_queryset,  # 分完页的数据
             'page_string':page_string}  # 生成的页码

    return render(request,'user_list.html',context)


def user_model_form_add(request):
    """添加用户（ModelForm版本）"""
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

def user_edit(request,nid):
    """编辑用户"""
    if request.method == 'GET':
        # 根据ID去数据库获取要编辑的那一行数据
        row_object = models.UserInfo.objects.filter(id=nid).first()
        form = UserModelFrom(instance=row_object)  # instance=row_object会默认将你获取到的值显示
        return render(request,'user_edit.html', {'form': form})
    row_object = models.UserInfo.objects.filter(id=nid).first()
    form = UserModelFrom(data=request.POST,instance=row_object)  # instance=row_object将提交的数据更新到row_object
    # instance 就是对象, instance.pk 就是id
    if form.is_valid():
        # 默认保存的是用户输入的所有数据，如果想要在用户输入以外增加一些值
        # form.instance.字段名=值

        # 如果数据合法，保存到数据库
        form.save()
        return redirect('/user/list/')
    return render(request, "user_edit.html", {'form': form})

def user_delete(request,nid):
    """删除用户"""
    # 删除
    models.UserInfo.objects.filter(id=nid).delete()
    # 重定向回部门列表
    return redirect('/user/list/')