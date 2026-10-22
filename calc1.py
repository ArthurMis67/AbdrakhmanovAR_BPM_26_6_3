a = int(input("Введи первое число, сударь: "))
b = int(input("Введи второе число, сударь: "))
c = str(input("Введи знак, сударь: "))

if c == '+':
    print(a + b)
elif c == '-':
    print(a - b)
elif c == '*':
    print(a * b)
elif c == '/' and b != 0:
    print(a / b)
elif c == '//' and b != 0:
    print(a // b)
elif c == '%' and b != 0:
    print(a % b)
elif c == '**':
    print(a ** b)
else:
    print('у вас огреха, в вводных данных')