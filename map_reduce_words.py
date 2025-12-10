import string
import requests
import matplotlib.pyplot as plt
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict, Counter

# 1. Завантаження тексту
def get_text(url):
    """Завантажує текст із заданої URL-адреси."""
    try:
        response = requests.get(url)
        response.raise_for_status()  # Перевірка на помилки HTTP
        return response.text
    except requests.RequestException as e:
        print(f"Помилка завантаження: {e}")
        return None

# 2. Очищення тексту
def remove_punctuation(text):
    """Видаляє пунктуацію та переводить текст у нижній регістр."""
    return text.translate(str.maketrans("", "", string.punctuation))

# --- MAPREDUCE ЛОГІКА ---

def mapper(text_chunk):
    """
    Функція MAP: приймає фрагмент тексту, очищає його 
    і повертає частотний словник слів для цього фрагмента.
    """
    cleaned_text = remove_punctuation(text_chunk)
    words = cleaned_text.lower().split()
    return Counter(words)

def reducer(counters):
    """
    Функція REDUCE: об'єднує (сумує) кілька словників Counter в один.
    """
    total_counts = Counter()
    for counter in counters:
        total_counts.update(counter)
    return total_counts

def map_reduce(text, num_threads=4):
    """
    Головна функція MapReduce, яка використовує багатопотоковість.
    """
    # Розбиваємо текст на частини (chunks) для розподілу між потоками
    chunk_size = len(text) // num_threads
    chunks = [text[i:i + chunk_size] for i in range(0, len(text), chunk_size)]

    # Етап MAP: Паралельна обробка частин тексту
    with ThreadPoolExecutor(max_workers=num_threads) as executor:
        mapped_results = list(executor.map(mapper, chunks))

    # Етап REDUCE: Об'єднання результатів
    final_result = reducer(mapped_results)
    
    return final_result

# 3. Візуалізація
def visualize_top_words(word_counts, top_n=10):
    """
    Візуалізує топ-N найчастіших слів у вигляді горизонтальної гістограми.
    """
    # Отримуємо топ слів
    most_common = word_counts.most_common(top_n)
    
    # Розділяємо слова і їх кількість для графіка
    words = [item[0] for item in most_common]
    counts = [item[1] for item in most_common]

    # Оскільки barh будує знизу вгору, перевернемо списки, щоб топ-1 був зверху
    words.reverse()
    counts.reverse()

    plt.figure(figsize=(10, 6))
    plt.barh(words, counts, color='skyblue')
    plt.xlabel('Frequency')
    plt.ylabel('Words')
    plt.title(f'Top {top_n} Most Frequent Words')
    plt.grid(axis='x', linestyle='--', alpha=0.7)
    plt.show()

# --- ГОЛОВНИЙ БЛОК ---

if __name__ == "__main__":
    # URL для прикладу (Книга "Гордість і упередження" з Project Gutenberg)
    url = "https://www.gutenberg.org/files/1342/1342-0.txt"
    
    print(f"Завантаження тексту з {url}...")
    text = get_text(url)
    
    if text:
        print("Виконання MapReduce аналізу...")
        # Виконуємо аналіз
        result = map_reduce(text)
        
        print("Побудова графіка...")
        # Візуалізуємо топ-10 слів
        visualize_top_words(result, top_n=10)
    else:
        print("Не вдалося отримати текст.")