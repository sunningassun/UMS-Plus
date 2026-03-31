from django.shortcuts import render,redirect
from django.core.exceptions import ValidationError

from app01 import models
from app01.utils.pagination import Pagination

from app01.utils.form import AdminModelForm
from app01.utils.form import AdminEditModelForm
from app01.utils.form import AdminResetModelForm

from sklearn.utils.extmath import row_norms


def admin_list(request):
    """管理员列表"""

    # info_dict=request.session['info']
    # print(info_dict['id'])
    # print(info_dict['name'])

    # 检查用户是否登录
    # 用户发来请求，获取cookie中的随机字符串，拿到session中有没有
    # request.session['info']
    info=request.session.get('info')
    if not info:
        return redirect('/login/')

    data_dict = {}
    search_data = request.GET.get('q', '')
    if search_data:
        data_dict = {'name__contains': search_data}

    queryset=models.Admin.objects.filter(**data_dict)

    page_object = Pagination(request, queryset)
    page_string = page_object.html()
    page_queryset = page_object.page_queryset

    context={
        'search_data': search_data,
        'queryset': page_queryset,  # 分完页的数据
        'page_string': page_string
    }
    return render(request,'admin_list.html',context)

from django import forms
from app01.utils.bootstrap import BootStrapModelForm




def admin_add(request):
    """添加管理员"""
    title='新建管理员'
    if request.method=='GET':
        form=AdminModelForm()
        return render(request,'change.html',{'form':form,"title":title})
    form = AdminModelForm(data=request.POST)
    if form.is_valid():
        # 如果数据合法，保存到数据库
        form.save()
        return redirect('/admin/list/')

    # 校验失败（在页面上显示错误信息）
    return render(request, "change.html", {'form': form,"title":title})

def admin_edit(request,nid):
    """编辑管理员"""
    title='编辑管理员'
    # 根据ID去数据库获取要编辑的那一行数据
    row_object = models.Admin.objects.filter(id=nid).first()
    if not row_object:
        return render(request,'error.html',{'msg':'数据不存在'})

    if request.method=='GET':
        form =AdminEditModelForm(instance=row_object)
        return render(request,'change.html',{'form':form,'title':title})

    form = AdminEditModelForm(data=request.POST,instance=row_object)
    if form.is_valid():
        # 如果数据合法，保存到数据库
        form.save()
        return redirect('/admin/list/')
    return render(request, 'change.html', {'form': form, 'title': title})

def admin_delete(request,nid):
    """删除管理员"""
    # 删除
    models.Admin.objects.filter(id=nid).delete()
    # 重定向回部门列表
    return redirect('/admin/list/')



def admin_reset(request,nid):
    row_object = models.Admin.objects.filter(id=nid).first()
    if not row_object:
        return redirect('/admin/')
    title='重置密码 - {}'.format(row_object.name)
    if request.method=='GET':
        form=AdminResetModelForm()
        return render(request, 'change.html', {'form': form, 'title': title})

    form = AdminResetModelForm(data=request.POST,instance=row_object)
    if form.is_valid():
        form.save()
        return redirect('/admin/list/')
    return render(request, 'change.html', {'form': form, 'title': title})