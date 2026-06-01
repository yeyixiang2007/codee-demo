def is_prime(n: int) -> bool:
    """判断一个正整数是否为素数。"""
    if n < 2:
        return False
    if n < 4:
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False
    i = 5
    while i * i <= n:
        if n % i == 0 or n % (i + 2) == 0:
            return False
        i += 6
    return True


if __name__ == "__main__":
    test_cases = [0, 1, 2, 3, 4, 5, 16, 17, 97, 100, 104729]
    for num in test_cases:
        result = is_prime(num)
        print(f"{num} -> {'素数' if result else '非素数'}")
