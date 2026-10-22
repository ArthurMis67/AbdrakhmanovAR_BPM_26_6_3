a = int(input("Введи первое число, сударь: "))
b = int(input("Введи второе число, сударь: "))
c = str(input("Введи знак, сударь: "))
def plus(a,b):
    print(a+b)
def minus(a,b):
    print(a-b)
def umnoj(a,b):
    print(a*b)
def delit(a,b):
    print(a/b)
def delitnacelo(a,b):
    print(a//b)
def ostatok(a,b):
    print(a%b)
if c == '+':
    plus(a, b)
elif c == '-':
    minus(a, b)
elif c == '*':
    umnoj(a ,b)
elif c == '/' and b != 0:
    delit(a, b)
elif c == '//' and b != 0:
    delitnacelo(a, b)
elif c == '%' and b != 0:
    ostatok(a, b)
else:
    print('у вас огреха, в вводных данных')