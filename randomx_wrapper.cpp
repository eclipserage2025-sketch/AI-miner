#include "RandomX/src/randomx.h"
#include <iostream>
#include <vector>
#include <string>
#include <cstring>
#include <mutex>

extern "C" {
    randomx_cache* cache = nullptr;
    randomx_vm* vm = nullptr;
    std::mutex mtx;

    void init_randomx(const char* key) {
        std::lock_guard<std::mutex> lock(mtx);
        if (vm) {
            randomx_destroy_vm(vm);
            vm = nullptr;
        }
        if (cache) {
            randomx_release_cache(cache);
            cache = nullptr;
        }
        randomx_flags flags = randomx_get_flags();
        cache = randomx_alloc_cache(flags);
        randomx_init_cache(cache, key, strlen(key));
        vm = randomx_create_vm(flags, cache, nullptr);
    }

    void calculate_hash(const char* data, int data_len, char* output) {
        std::lock_guard<std::mutex> lock(mtx);
        if (vm) {
            randomx_calculate_hash(vm, data, data_len, output);
        }
    }

    void close_randomx() {
        std::lock_guard<std::mutex> lock(mtx);
        if (vm) {
            randomx_destroy_vm(vm);
            vm = nullptr;
        }
        if (cache) {
            randomx_release_cache(cache);
            cache = nullptr;
        }
    }
}
