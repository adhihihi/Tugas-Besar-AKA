import random
from pathlib import Path
from time import perf_counter
from typing import Callable, Iterable, List, Tuple

import altair as alt
import pandas as pd
import streamlit as st

DATA_PATH = Path(__file__).with_name("names.txt")

def load_names() -> List[str]:
    if DATA_PATH.exists():
        return [
            line.strip() for line in DATA_PATH.read_text(encoding="utf-8").splitlines() if line.strip()
        ]

    return []

def bubble_sort_iterative(items: List[str]) -> List[str]:
    arr = list(items)
    n = len(arr)

    for i in range(n):
        swapped = False

        for j in range(0, n - i - 1):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swapped = True

        if not swapped:
            break

    return arr

def merge_sort_recursive(items: List[str]) -> List[str]:
    if len(items) <= 1:
        return list(items)

    mid = len(items) // 2
    left = merge_sort_recursive(items[:mid])
    right = merge_sort_recursive(items[mid:])

    return _merge(left, right)

def _merge(left: List[str], right: List[str]) -> List[str]:
    merged: List[str] = []
    i = j = 0

    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1

    merged.extend(left[i:])
    merged.extend(right[j:])

    return merged

def time_algorithm(func: Callable[[List[str]], List[str]], data: Iterable[str]) -> Tuple[float, List[str]]:
    start = perf_counter()
    sorted_data = func(list(data))
    elapsed_ms = (perf_counter() - start) * 1000

    return elapsed_ms, sorted_data

def benchmark(
    data: List[str],
    sizes: List[int],
    algorithms: List[Tuple[str, Callable[[List[str]], List[str]]]],
    repeats: int = 3,
) -> pd.DataFrame:
    records = []

    for size in sizes:
        subset = data[:size]

        for name, func in algorithms:
            durations = []

            for _ in range(repeats):
                shuffled = subset.copy()
                random.shuffle(shuffled)
                elapsed_ms, _ = time_algorithm(func, shuffled)
                durations.append(elapsed_ms)

            records.append(
                {
                    "Input Size": size,
                    "Algoritma": name,
                    "Rata-rata (ms)": sum(durations) / len(durations),
                }
            )

    return pd.DataFrame.from_records(records)

def main() -> None:
    st.set_page_config(page_title="Perbandingan Bubble Sort vs Merge Sort", page_icon="🧮", layout="wide")
    st.title("Perbandingan Bubble Sort Iteratif vs Merge Sort Rekursif")
    st.markdown(
        """
        Aplikasi Streamlit untuk membandingkan dua pendekatan pengurutan kata (nama orang):

        - **Bubble sort (iteratif)** — kompleksitas waktu: O(n²)
        - **Merge sort (rekursif)** — kompleksitas waktu: O(n log n)

        Dataset bawaan memuat 5000 nama (1 nama per baris).
        """
    )

    names = load_names()
    if not names:
        st.error("Dataset tidak ditemukan. Pastikan file `names.txt` tersedia di folder aplikasi.")
        return

    preview_count = min(10, len(names))
    st.write("Contoh data:", names[:preview_count])

    st.divider()
    st.subheader("Uji Pengurutan Sekali Klik")
    sample_size = st.slider(
        "Jumlah data yang akan diuji",
        min_value=1,
        max_value=len(names),
        value=min(100, len(names)),
        step=1,
    )
    sample_data = names[:sample_size]
    random.shuffle(sample_data)

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Jalankan Bubble Sort (iteratif)"):
            with st.spinner("Memproses bubble sort..."):
                elapsed_ms, sorted_data = time_algorithm(bubble_sort_iterative, sample_data)
            st.write(f"Waktu eksekusi: **{elapsed_ms:.3f} ms**")
            st.write("Hasil terurut (20 teratas):", sorted_data[:20])

    with col2:
        if st.button("Jalankan Merge Sort (rekursif)"):
            with st.spinner("Memproses merge sort..."):
                elapsed_ms, sorted_data = time_algorithm(merge_sort_recursive, sample_data)
            st.write(f"Waktu eksekusi: **{elapsed_ms:.3f} ms**")
            st.write("Hasil terurut (20 teratas):", sorted_data[:20])

    st.divider()
    st.subheader("Benchmark Berbagai Ukuran Masukan")
    default_sizes = [1, 10, 20, 50, 100, 200, 400, 600, 800, 1000, 2000, 3000, 4000, 5000]
    max_available = len(names)
    sizes = [s for s in default_sizes if s <= max_available]
    size_input = st.text_input(
        "Ukuran input (dipisah koma). Kosongkan untuk menggunakan nilai bawaan.",
        value=",".join(str(s) for s in sizes),
    )
    try:
        custom_sizes = sorted({int(x) for x in size_input.split(",") if x.strip()})
        sizes = [s for s in custom_sizes if 1 <= s <= max_available]
    except ValueError:
        st.warning("Format ukuran input tidak valid, menggunakan nilai bawaan.")
    if not sizes:
        sizes = [s for s in default_sizes if s <= max_available]
        st.info("Ukuran input kosong setelah penyaringan, menggunakan nilai bawaan.")

    repeats = st.slider("Pengulangan per ukuran (untuk rata-rata)", min_value=1, max_value=5, value=3)
    if st.button("Hitung dan Tampilkan Grafik"):
        with st.spinner("Menjalankan benchmark, mohon tunggu..."):
            df = benchmark(
                data=names,
                sizes=sizes,
                algorithms=[
                    ("Bubble Sort (iteratif)", bubble_sort_iterative),
                    ("Merge Sort (rekursif)", merge_sort_recursive),
                ],
                repeats=repeats,
            )
        st.dataframe(df)

        chart = (
            alt.Chart(df)
            .mark_line(point=True)
            .encode(
                x=alt.X("Input Size", title="Ukuran input (n)"),
                y=alt.Y("Rata-rata (ms)", title="Waktu rata-rata (ms)", scale=alt.Scale(zero=False)),
                color=alt.Color("Algoritma", title="Algoritma"),
                tooltip=["Algoritma", "Input Size", alt.Tooltip("Rata-rata (ms)", format=".3f")],
            )
            .properties(height=400)
        )
        st.altair_chart(chart, width='stretch')

        st.markdown(
            """
            **Interpretasi cepat:**

            - Bubble sort menunjukkan pertumbuhan kuadrat, waktu meningkat tajam ketika n membesar.
            - Merge sort tumbuh lebih pelan (n log n) dan menjadi jauh lebih efisien untuk input besar.
            - Perbedaan makin jelas pada ukuran > 200 elemen.
            """
        )

    st.divider()
    st.subheader("Ringkasan Kompleksitas Teoritis")
    st.markdown(
        """
        - **Bubble sort iteratif**: Best O(n) (sudah terurut), Average/Worst O(n?). In-place, implementasi sederhana tetapi pertumbuhan kuadrat membuatnya tidak praktis untuk n ribuan.
        - **Merge sort rekursif**: Best/Average/Worst O(n log n), memerlukan ruang ekstra O(n) untuk array bantu, stabil, jauh lebih efisien pada input besar/acak.
        """
    )


if __name__ == "__main__":
    main()
