"""Benchmark linear probing open addressing and chaining."""

import math
import random


TABLE_SIZE = 10007


def hash_plate(plate):
    return sum((index + 1) * ord(character) for index, character in enumerate(plate)) % TABLE_SIZE


def insert_open_addressing(table, key):
    start = hash_plate(key)
    probes = 1
    position = start
    while table[position] is not None:
        position = (position + 1) % len(table)
        probes += 1
    table[position] = key
    return probes


def lookup_open_addressing(table, key):
    position = hash_plate(key)
    probes = 1
    while table[position] is not None:
        if table[position] == key:
            return probes
        position = (position + 1) % len(table)
        probes += 1
    return probes


def chain_average_lookup(number_of_keys, table_size):
    """Ước tính danh sách chaining: lambda / 2 cộng 1 cho phép tra."""
    load_factor = number_of_keys / table_size
    return 1.0 + load_factor / 2.0


def benchmark_open_addressing(load_factor):
    random.seed(20)
    table = [None] * TABLE_SIZE
    key_count = int(TABLE_SIZE * load_factor)
    keys = set()
    while len(keys) < key_count:
        keys.add("%02dA%05d" % (random.randint(10, 99), random.randint(0, 99999)))
    key_list = list(keys)
    for key in key_list:
        insert_open_addressing(table, key)
    total_probes = sum(lookup_open_addressing(table, key) for key in key_list)
    return total_probes / len(key_list)


if __name__ == "__main__":
    for load in (0.50, 0.75, 0.90, 0.99):
        count = int(TABLE_SIZE * load)
        open_average = benchmark_open_addressing(load)
        chain_average = chain_average_lookup(count, TABLE_SIZE)
        print("%.2f: open=%.4f, chain=%.4f" % (load, open_average, chain_average))
