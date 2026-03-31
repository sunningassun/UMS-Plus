from django.contrib.contenttypes.fields import GenericForeignKey
from django.db import models

# Create your models here.
class Department(models.Model):
    """部门表"""
    # id = models.BigAutoField(verbose_name='ID', primary_key=True)
    title=models.CharField(verbose_name='标题',max_length=32)

    def __str__(self):
        return self.title

class UserInfo(models.Model):
    """员工表"""
    name=models.CharField(verbose_name='姓名',max_length=16)
    password=models.CharField(verbose_name='密码',max_length=64)
    age=models.IntegerField(verbose_name='年龄')
    account=models.DecimalField(verbose_name='账号余额',max_digits=10,decimal_places=2,default=0)
    create_time=models.DateField(verbose_name='入职时间')

    # 级连删除 on_delete=models.CASCADE
    depart=models.ForeignKey(verbose_name='部门',to='Department',on_delete=models.CASCADE)
    # 置空 null=True,blank=True,on_delete=models.SET_NULL
    # depart = models.ForeignKey(to='Department',null=True,blank=True,on_delete=models.SET_NULL)

    gender_choice=(
        (1,'男'),
        (2,'女'),
    )
    gender=models.SmallIntegerField(verbose_name='性别',choices=gender_choice)

class IP(models.Model):
    ip_address = models.CharField(verbose_name='IP 地址', max_length=45, blank=True, null=True)
    login_time = models.DateTimeField(auto_now_add=True)  # 记录登录时间

class Admin(models.Model):
    """管理员"""
    name=models.CharField(verbose_name='用户名',max_length=32)
    password=models.CharField(verbose_name='密码',max_length=64)






    # price=models.IntegerField(verbose_name='价格')
    # lever_choices=(
    #     (1,'1级'),
    #     (2,'2级'),
    #     (3,'3级'),
    #     (4,'4级'),
    # )
    # lever=models.SmallIntegerField(verbose_name='基别',choices=lever_choices,default=1)
    # status_choices=(
    #     (1,'已占用'),
    #     (2,'未使用'),
    # )
    # status=models.SmallIntegerField(verbose_name='状态',choices=status_choices,default=2)























