def clcal(a1, b1, c1):
    if c1 == '+':
        print(a1 + b1)
    elif c1 == '-':
        print(a1 - b1)
    elif c1 == '*':
        print(a1 * b1)
    elif c1 == '/' and b1 != 0:
        print(a1 / b1)
    elif c1 == '//' and b1 != 0:
        print(a1 // b1)
    elif c1 == '%' and b1 != 0:
        print(a1 % b1)
    elif c1 == '**':
        print(a1 ** b1)
    else:
        print('у вас огреха, в вводных данных')
while True:
    a = int(input("Введи первое число, сударь: "))
    b = int(input("Введи второе число, сударь: "))
    c = str(input("Введи знак, сударь: "))
    clcal(a, b, c)