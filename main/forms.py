# from django import forms
# from django.contrib.auth.forms import UserCreationForm
# from django.contrib.auth.models import User
# from django.core.exceptions import ValidationError
# import re
# from .models import DesignRequest, Category
#
#
# class CustomUserCreationForm(UserCreationForm):
#
#     error_css_class = 'is-invalid'
#     required_css_class = 'is-required'
#
#     full_name = forms.CharField(
#         max_length=254,
#         label="ФИО",
#         help_text="Введите фамилию, имя и отчество кириллицей через пробел. Допускается дефис внутри слова."
#     )
#     agree_to_terms = forms.BooleanField(
#         required=True,
#         label="Согласие на обработку персональных данных",
#         error_messages={'required': 'Вы должны согласиться с обработкой персональных данных.'}
#     )
#
#     class Meta:
#         model = User
#         fields = ("username", "email", "password1", "password2")
#         help_texts = {
#             'username': "Только латинские буквы и дефис.",
#             'email': "Введите действительный адрес электронной почты.",
#         }
#
#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
#         # По заданию email обязателен, хотя в модели User он формально может быть пустым.
#         self.fields['email'].required = True
#         self.fields['username'].widget.attrs.update({'placeholder': 'Введите логин'})
#         self.fields['email'].widget.attrs.update({'placeholder': 'Введите email'})
#         self.fields['password1'].widget.attrs.update({'placeholder': 'Введите пароль'})
#         self.fields['password2'].widget.attrs.update({'placeholder': 'Повторите пароль'})
#         self.fields['full_name'].widget.attrs.update({'placeholder': 'Введите Фамилию Имя Отчество'})
#
#     def clean_username(self):
#         username = self.cleaned_data.get('username')
#         if User.objects.filter(username__iexact=username).exists():
#             raise ValidationError("Пользователь с таким логином уже существует.")
#         if not re.fullmatch(r'[A-Za-z-]+', username or ''):
#             raise ValidationError("Логин должен содержать только латинские буквы и дефис.")
#         return username
#
#     def clean_email(self):
#         email = self.cleaned_data.get('email')
#         if email and User.objects.filter(email__iexact=email).exists():
#             raise ValidationError("Пользователь с таким email уже существует.")
#         return email
#
#     def clean_password2(self):
#         password1 = self.cleaned_data.get("password1")
#         password2 = self.cleaned_data.get("password2")
#         if password1 and password2 and password1 != password2:
#             raise ValidationError("Пароли не совпадают.")
#         return password2
#
#     def clean_full_name(self):
#         full_name = ' '.join((self.cleaned_data.get('full_name') or '').split())
#         # Только кириллица, дефис внутри слова и пробел между словами; минимум два слова.
#         pattern = r'[А-Яа-яЁё]+(?:-[А-Яа-яЁё]+)*(?:\s+[А-Яа-яЁё]+(?:-[А-Яа-яЁё]+)*)+'
#         if not re.fullmatch(pattern, full_name):
#             raise ValidationError(
#                 "ФИО должно состоять минимум из двух слов, содержать только кириллические буквы, пробелы и дефис."
#             )
#         return full_name
#
#     def save(self, commit=True):
#         user = super().save(commit=False)
#         name_parts = self.cleaned_data["full_name"].split()
#         user.last_name = name_parts[0]
#         user.first_name = ' '.join(name_parts[1:])
#         user.email = self.cleaned_data["email"]
#         if commit:
#             user.save()
#         return user
#
#
# class DesignRequestForm(forms.ModelForm):
#
#     error_css_class = 'is-invalid'
#
#     class Meta:
#         model = DesignRequest
#         fields = ['title', 'description', 'category', 'plan_image']
#         labels = {
#             'title': 'Название заявки',
#             'description': 'Описание',
#             'category': 'Категория',
#             'plan_image': 'Фото или план помещения (jpg, jpeg, png, bmp, до 2Мб)',
#         }
#         widgets = {
#             'description': forms.Textarea(attrs={
#                 'rows': 4,
#                 'placeholder': 'Введите подробное описание помещения и пожеланий к дизайну...'
#             }),
#             'title': forms.TextInput(attrs={
#                 'placeholder': 'Краткое название заявки'
#             }),
#         }
#
#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
#         for field_name in self.fields:
#             self.fields[field_name].required = True
#
#
# class ChangeStatusForm(forms.ModelForm):
#
#     error_css_class = 'is-invalid'
#
#     class Meta:
#         model = DesignRequest
#         fields = ['status', 'design_image', 'admin_comment']
#         labels = {
#             'status': 'Новый статус',
#             'design_image': 'Изображение дизайна (требуется для статуса "Выполнено")',
#             'admin_comment': 'Комментарий (требуется для статуса "Принято в работу")',
#         }
#         widgets = {
#             'admin_comment': forms.Textarea(attrs={
#                 'rows': 3,
#                 'placeholder': 'Введите комментарий для пользователя...'
#             }),
#         }
#
#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
#         self.fields['design_image'].required = False
#         self.fields['admin_comment'].required = False
#         # Из «Новой» заявки можно перейти только в «Принято в работу» или «Выполнено».
#         if self.instance and self.instance.status == 'new':
#             self.fields['status'].choices = [
#                 choice for choice in DesignRequest.STATUS_CHOICES if choice[0] != 'new'
#             ]
#
#     def clean(self):
#         cleaned_data = super().clean()
#         status = cleaned_data.get('status')
#         design_image = cleaned_data.get('design_image')
#         admin_comment = cleaned_data.get('admin_comment')
#
#         if status == 'completed' and not design_image:
#             self.add_error('design_image', 'Для статуса "Выполнено" необходимо прикрепить изображение дизайна.')
#         if status == 'in_progress' and not admin_comment:
#             self.add_error('admin_comment', 'Для статуса "Принято в работу" необходимо указать комментарий.')
#         return cleaned_data
#
#
# class CategoryForm(forms.ModelForm):
#
#     class Meta:
#         model = Category
#         fields = ['name']
#         labels = {'name': 'Название категории'}
#         widgets = {
#             'name': forms.TextInput(attrs={
#                 'placeholder': 'Введите название категории, например, 3D-дизайн'
#             }),
#         }
#
#     def clean_name(self):
#         name = (self.cleaned_data.get('name') or '').strip()
#         if not name:
#             raise ValidationError("Введите название категории.")
#         if Category.objects.filter(name__iexact=name).exclude(pk=self.instance.pk).exists():
#             raise ValidationError("Категория с таким названием уже существует.")
#         return name
