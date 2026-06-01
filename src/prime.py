def is_prime(n: int) -> bool:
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


def find_primes(limit: int) -> list[int]:
    return [n for n in range(2, limit + 1) if is_prime(n)]


if __name__ == "__main__":
    num = 29
    print(f"{num} 是素数: {is_prime(num)}")
    print(f"100 以内的素数: {find_primes(100)}")
