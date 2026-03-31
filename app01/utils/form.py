from django import forms
from app01 import models
from django.core.exceptions import ValidationError
from app01.utils.bootstrap import BootStrapModelForm

from app01.utils.encrypt import md5

# ################################### ModelForm示例 ####################################################
class UserModelFrom(BootStrapModelForm):
    confirm_password = forms.CharField(
        label='确认密码',
        widget=forms.PasswordInput
    )

    class Meta:
        model = models.UserInfo
        fields = ["name", "password", "age", "account", "create_time", "gender", "depart"]
        widgets = {
            'password': forms.PasswordInput(render_value=True)
        }

    # 加密
    def clean_password(self):
        pwd = self.cleaned_data.get('password')
        return md5(pwd)

    # 验证密码是否相同
    def clean_confirm_password(self):
        # print(self.cleaned_data)
        pwd = self.cleaned_data.get('password')
        confirm = md5(self.cleaned_data.get('confirm_password'))
        if confirm != pwd:
            raise ValidationError('与之前的密码不一致')
        # 返回什么，此字段以后保存到数据库就是什么
        return confirm

class AdminModelForm(BootStrapModelForm):

    confirm_password=forms.CharField(
        label='确认密码',
        widget=forms.PasswordInput
    )

    class Meta:
        model=models.Admin
        fields=['name','password','confirm_password']
        widgets = {
            'password':forms.PasswordInput(render_value=True)
        }

    # 加密
    def clean_password(self):
        pwd=self.cleaned_data.get('password')
        return md5(pwd)
    # 验证密码是否相同
    def clean_confirm_password(self):
        # print(self.cleaned_data)
        pwd = self.cleaned_data.get('password')
        confirm = md5(self.cleaned_data.get('confirm_password'))
        if confirm != pwd:
            raise ValidationError('与之前的密码不一致')
        # 返回什么，此字段以后保存到数据库就是什么
        return confirm

class AdminEditModelForm(BootStrapModelForm):
    class Meta:
        model=models.Admin
        fields=['name']

class AdminResetModelForm(BootStrapModelForm):
    confirm_password = forms.CharField(
        label='确认密码',
        widget=forms.PasswordInput
    )
    class Meta:
        model=models.Admin
        fields=['password','confirm_password']
        widgets = {
            'password': forms.PasswordInput(render_value=True)
        }
    # 加密
    def clean_password(self):
        pwd=self.cleaned_data.get('password')
        md5_pwd=md5(pwd)

        # 去数据库校验当前密码和新输入密码是否一致
        exists = models.Admin.objects.exclude(id=self.instance.pk).filter(password=md5_pwd).exists()
        if exists:
            raise ValidationError('不能与之前的密码一致')
        return md5_pwd
    def clean_mobile(self):
        txt_mobile = self.cleaned_data['title']
        exists=models.Department.objects.filter(title=txt_mobile).exists()
        # 如果是自己修改，自己成为了重复值
        # exists = models.Department.objects.exclude(id=self.instance.pk).filter(title=txt_mobile).exists()
        if exists:
            raise ValidationError('重复')
        return txt_mobile
    # 验证密码是否相同
    def clean_confirm_password(self):
        # print(self.cleaned_data)
        pwd = self.cleaned_data.get('password')
        confirm = md5(self.cleaned_data.get('confirm_password'))
        if confirm != pwd:
            raise ValidationError('与之前的密码不一致')
        # 返回什么，此字段以后保存到数据库就是什么
        return confirm