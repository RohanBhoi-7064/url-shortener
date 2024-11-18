BASE62 = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"

def encode(num):
    if num == 0:
        return BASE62[0]
        
    arr = []
    base = len(BASE62)
    while num:
        num, rem = divmod(num, base)
        arr.append(BASE62[rem])
    arr.reverse()
    return ''.join(arr)

def decode(string):
    base = len(BASE62)
    limit = len(string)
    num = 0
    for i, char in enumerate(string):
        power = limit - i - 1
        num += BASE62.index(char) * (base ** power)
    return num
