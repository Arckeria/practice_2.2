import os
import time
import ctypes
import platform
from datetime import datetime


class MinimalWindowsMonitor:
    def __init__(self):
        self.update_interval = 2

    def get_memory_info(self):

        class MEMORYSTATUSEX(ctypes.Structure):
            _fields_ = [
                ("dwLength", ctypes.c_ulong),
                ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullExtendedVirtual", ctypes.c_ulonglong)
            ]

        memory_status = MEMORYSTATUSEX()
        memory_status.dwLength = ctypes.sizeof(MEMORYSTATUSEX)

        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(memory_status))

        return {
            'total': memory_status.ullTotalPhys,
            'used': memory_status.ullTotalPhys - memory_status.ullAvailPhys,
            'free': memory_status.ullAvailPhys,
            'percent': memory_status.dwMemoryLoad
        }

    def get_disk_info(self):
        import ctypes

        free_bytes = ctypes.c_ulonglong()
        total_bytes = ctypes.c_ulonglong()
        free_to_caller = ctypes.c_ulonglong()

        ctypes.windll.kernel32.GetDiskFreeSpaceExW(
            ctypes.c_wchar_p("C:\\"),
            ctypes.byref(free_to_caller),
            ctypes.byref(total_bytes),
            ctypes.byref(free_bytes)
        )

        total = total_bytes.value
        free = free_bytes.value
        used = total - free
        percent = (used / total) * 100 if total > 0 else 0

        return {
            'total': total,
            'used': used,
            'free': free,
            'percent': percent
        }

    def get_cpu_usage(self):
        import ctypes

        class FILETIME(ctypes.Structure):
            _fields_ = [
                ("dwLowDateTime", ctypes.c_uint32),
                ("dwHighDateTime", ctypes.c_uint32)
            ]

        idle1 = FILETIME()
        kernel1 = FILETIME()
        user1 = FILETIME()

        ctypes.windll.kernel32.GetSystemTimes(
            ctypes.byref(idle1),
            ctypes.byref(kernel1),
            ctypes.byref(user1)
        )

        time.sleep(0.5)

        idle2 = FILETIME()
        kernel2 = FILETIME()
        user2 = FILETIME()

        ctypes.windll.kernel32.GetSystemTimes(
            ctypes.byref(idle2),
            ctypes.byref(kernel2),
            ctypes.byref(user2)
        )

        def to_int64(ft):
            return (ft.dwHighDateTime << 32) | ft.dwLowDateTime

        idle1_val = to_int64(idle1)
        idle2_val = to_int64(idle2)
        kernel1_val = to_int64(kernel1)
        kernel2_val = to_int64(kernel2)
        user1_val = to_int64(user1)
        user2_val = to_int64(user2)

        sys1 = kernel1_val + user1_val
        sys2 = kernel2_val + user2_val

        if sys2 - sys1 == 0:
            return 0

        cpu_usage = ((sys2 - sys1) - (idle2_val - idle1_val)) / (sys2 - sys1) * 100
        return max(0, min(100, cpu_usage))

    def format_bytes(self, bytes_value):
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if bytes_value < 1024.0:
                return f"{bytes_value:.1f} {unit}"
            bytes_value /= 1024.0
        return f"{bytes_value:.1f} PB"

    def run(self):
        try:
            while True:
                os.system('cls')

                print("=" * 60)
                print("МИНИМАЛИСТИЧНЫЙ СИСТЕМНЫЙ МОНИТОР".center(60))
                print(f"Время: {datetime.now().strftime('%H:%M:%S')}")
                print("=" * 60)

                cpu = self.get_cpu_usage()
                bar = '█' * int(cpu / 5) + '░' * (20 - int(cpu / 5))
                print(f"\nCPU: [{bar}] {cpu:.1f}%")

                mem = self.get_memory_info()
                bar = '█' * int(mem['percent'] / 5) + '░' * (20 - int(mem['percent'] / 5))
                print(f"\nПАМЯТЬ: [{bar}] {mem['percent']:.1f}%")
                print(f"  Всего: {self.format_bytes(mem['total'])}")
                print(f"  Использовано: {self.format_bytes(mem['used'])}")
                print(f"  Свободно: {self.format_bytes(mem['free'])}")

                disk = self.get_disk_info()
                bar = '█' * int(disk['percent'] / 5) + '░' * (20 - int(disk['percent'] / 5))
                print(f"\nДИСК C:: [{bar}] {disk['percent']:.1f}%")
                print(f"  Всего: {self.format_bytes(disk['total'])}")
                print(f"  Использовано: {self.format_bytes(disk['used'])}")
                print(f"  Свободно: {self.format_bytes(disk['free'])}")

                print(f"\n\nОбновление через {self.update_interval} сек...")
                print("Нажмите stop для выхода")

                time.sleep(self.update_interval)

        except KeyboardInterrupt:
            print("\n\nЗавершение работы...")
        except Exception as e:
            print(f"\nОшибка: {e}")


if __name__ == "__main__":
    if platform.system() != "Windows":
        print("Эта программа работает только на Windows!")
    else:
        monitor = MinimalWindowsMonitor()
        monitor.run()