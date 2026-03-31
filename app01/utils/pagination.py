"""
自定义的分页组件,以后要使用：
在视图函数中
    def user_list(request):

        # 1.根据自己的情况筛选数据
        queryset=models.UserInfo.objects.all()

        # 2.实例化分页对象
        page_object=Pagination(request,queryset)

        page_queryset=page_object.page_queryset
        page_string=page_object.html()

        context={'search_data':search_data,

                 'queryset': page_queryset,  # 分完页的数据
                 'page_string':page_string}  # 生成的页码

        return render(request,'user_list.html',context)

在HTML中
    {% for obj in queryset %}
        {{obj.xx}}
    {% endfor %}
    <ul class="pagination">
        {{page_string}}
    </ul>
"""
from django.utils.safestring import mark_safe


class Pagination(object):
    def __init__(self,request,queryset,page_size=10,page_param='page',plus=5):
        """
        request:请求对象
        queryset:查询符号条件的数据（根据这个数据进行分页处理）
        page_size:每页显示多少条
        page_param:在URL中传递的获取分页的参数，如：/user/list/?page=1
        plus:显示当前页的前或后几页（页码）
        """

        import copy
        query_dict=copy.deepcopy(request.GET)
        query_dict._mutable=True
        self.query_dict=query_dict

        page=request.GET.get(page_param,"1")
        if page.isdecimal():
            page=int(page)
        else:
            page=1
        self.page=page
        self.page_size=page_size
        self.start=(page-1)*page_size
        self.end=page*page_size
        self.page_param=page_param

        self.page_queryset=queryset[self.start:self.end]

        total_count=queryset.count()
        total_page_count,div=divmod(total_count,page_size)
        if div:
            total_page_count+=1
        self.total_page_count=total_page_count
        self.plus=plus

    def html(self):
        # 计算出当前页的前5页、后5页
        if self.total_page_count <= 2 * self.plus +1:
            # 数据库中数据比较少，不到11页
            start_page=1
            end_page=self.total_page_count
        else:
            # 数据库中的数据多，大于11页
            # 当前页小于5页
            if self.page<=self.plus:
                start_page=1
                end_page=2*self.plus+1
            else:
                # 当前页大于5
                if (self.page+self.plus)>self.total_page_count:
                    start_page = self.total_page_count-2*self.plus
                    end_page = 2 * self.total_page_count
                else:
                    start_page = self.page-self.plus
                    end_page = self.page+self.plus
        # 页码
        page_str_list=[]

        self.query_dict.setlist(self.page_param,[1])

        page_str_list.append(f'<li class="page-item"><a class="page-link" href="?{self.query_dict.urlencode()}">首页</a></li>')

        # 上一页
        if self.page > 1:
            self.query_dict.setlist(self.page_param, [self.page - 1])
            prev = f'<li class="page-item"><a class="page-link" href="?{self.query_dict.urlencode()}">上一页</a></li>'
        else:
            prev = f'<li class="page-item disabled"><a class="page-link" href="#" tabindex="-1" aria-disabled="true">上一页</a></li>'
        page_str_list.append(prev)

        # 页面
        for i in range(start_page, end_page + 1):
            self.query_dict.setlist(self.page_param, [i])
            if i == self.page:
                ele = f'<li class="page-item active" aria-current="page"><a class="page-link" href="?{self.query_dict.urlencode()}">{i}</a></li>'
            else:
                ele = f'<li class="page-item"><a class="page-link" href="?{self.query_dict.urlencode()}">{i}</a></li>'
            page_str_list.append(ele)

        # 下一页
        if self.page < self.total_page_count:
            self.query_dict.setlist(self.page_param, [self.page + 1])
            next_page = f'<li class="page-item"><a class="page-link" href="?{self.query_dict.urlencode()}">下一页</a></li>'
        else:
            next_page = f'<li class="page-item disabled"><a class="page-link" href="#" tabindex="-1" aria-disabled="true">下一页</a></li>'
        page_str_list.append(next_page)

        # 尾页
        self.query_dict.setlist(self.page_param, [self.total_page_count])
        page_str_list.append(
            f'<li class="page-item"><a class="page-link" href="?{self.query_dict.urlencode()}">尾页</a></li>')

        search_string = f"""
              <li class="page-item ml-auto">
                  <form class="form-inline" method="get">
                      <input name="page" type="text" class="form-control mr-sm-2" placeholder="页码" style="width: 88px;">
                      <button type="submit" class="btn btn-outline-secondary">跳转</button>
                  </form>
              </li>
              """

        page_str_list.append(search_string)
        page_string=mark_safe("".join(page_str_list))

        return page_string