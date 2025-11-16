from typing import List
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
import random


class QuantumKeyGeneration:
    """
    Класс для генерации ключей и выполнения квантовых измерений.
    """

    # Определяем возможные состояния кубитов
    states_of_qubits = ["|1⟩|+⟩", "|1⟩|-⟩", "|0⟩|+⟩", "|0⟩|-⟩"]
    # Определяем возможные базисы для измерений
    basis = ["(+)", "(x)"]

    @staticmethod
    def quantum_random_choice(options: List[str]) -> str:
        """
        Генерирует случайный выбор из заданных опций с помощью измерений квантовых кубитов.
        """
        # Определяем количество кубитов, необходимое для кодирования всех опций
        num_qubits = len(bin(len(options) - 1)) - 2
        circuit = QuantumCircuit(num_qubits)

        # Применяем H-гейт для создания суперпозиции
        circuit.h(range(num_qubits))
        circuit.measure_all()  # Измеряем все кубиты

        # Симуляция квантовой схемы
        simulator = AerSimulator()
        result = simulator.run(circuit).result()
        counts = result.get_counts()  # Получаем результаты измерений

        # Находим наиболее вероятный результат
        binary_result = max(counts, key=counts.get)
        index = int(binary_result, 2)  # Преобразуем результат в индекс
        return options[index % len(options)]  # Возвращаем выбор из опций

    @staticmethod
    def gen_qubits(num_qubits: int) -> List[str]:
        """
        Генерирует список состояний кубитов с использованием квантовой случайности.
        """
        # Генерируем список состояний для каждого кубита
        return [
            QuantumKeyGeneration.quantum_random_choice(
                QuantumKeyGeneration.states_of_qubits
            )
            for _ in range(num_qubits)
        ]

    @staticmethod
    def gen_basis() -> str:
        """Генерирует один базис для всех кубитов."""
        # Генерируем случайный базис для измерений
        return QuantumKeyGeneration.quantum_random_choice(QuantumKeyGeneration.basis)

    @staticmethod
    def prepare_qubit(circuit: QuantumCircuit, qubit: str, idx: int):
        """Подготавливает состояние кубита."""
        # Подготовка кубита в зависимости от его состояния
        if qubit.startswith("|1⟩"):
            circuit.x(idx)  # Применяем X-гейт для состояния |1⟩
        if "|-⟩" in qubit:
            circuit.h(idx)  # Применяем H-гейт
            circuit.z(idx)  # Применяем Z-гейт
        elif "|+⟩" in qubit:
            circuit.h(idx)  # Применяем H-гейт для состояния |+⟩

    @staticmethod
    def measure_qubits(circuit: QuantumCircuit, basis: str, num_qubits: int):
        """Измеряет кубиты в заданном базисе."""
        # Если базис (x), применяем H-гейты для всех кубитов перед измерением
        if basis == "(x)":
            for i in range(num_qubits):
                circuit.h(i)
        circuit.measure_all()  # Выполняем измерение всех кубитов

    @staticmethod
    def simulate(circuit: QuantumCircuit) -> dict:
        """Симулирует квантовую схему."""
        simulator = AerSimulator()
        result = simulator.run(circuit).result()
        return result.get_counts()  # Получаем результаты измерений

    @staticmethod
    def simulate_and_get_key(circuit: QuantumCircuit, num_qubits: int) -> List[int]:
        """Симулирует квантовую схему и извлекает ключ из наиболее вероятных результатов измерений."""
        counts = QuantumKeyGeneration.simulate(circuit)
        # Находим наиболее вероятный результат
        most_likely_result = max(counts, key=counts.get)
        return [int(bit) for bit in most_likely_result.zfill(num_qubits)]

    @staticmethod
    def extract_key(
        alice_basis: str, bob_basis: str, alice_results: str, bob_results: str
    ) -> List[int]:
        """Генерирует ключ из измерений с согласованным базисом."""
        # Извлекаем биты, если Алиса и Боб использовали одинаковый базис
        return [
            int(a_bit)
            for a_basis, b_basis, a_bit, b_bit in zip(
                alice_basis, bob_basis, alice_results, bob_results
            )
            if a_basis == b_basis
        ]

    @staticmethod
    def gen_answer_bob() -> int:
        """
        Генерирует случайный ответ Боба.
        """
        return random.randint(0, 1)  # Случайный ответ (0 или 1)

    @staticmethod
    def describe_measurement_results(results: List[int], sender: str):
        """
        Формирует описание результатов измерений для отправителя.
        """
        description = f"{sender} отправляет: {''.join(map(str, results))}"
        print(description)


# Основная программа
if __name__ == "__main__":
    num_qubits = 4  # Количество кубитов
    # Генерируем состояния кубитов для Алисы и Боба
    qubits_A = QuantumKeyGeneration.gen_qubits(num_qubits)
    qubits_B = QuantumKeyGeneration.gen_qubits(num_qubits)

    # Генерация базиса для измерений для Алисы и Боба
    basis_A = QuantumKeyGeneration.gen_basis()
    basis_B = QuantumKeyGeneration.gen_basis()

    # Выводим состояния кубитов Алисы и Боба
    print(f"Кубиты Алисы: {qubits_A}")
    print(f"Кубиты Боба: {qubits_B}")

    # Выводим, какие базисы выбрали Алиса и Боб
    print(f"Алиса выбрала базис: {basis_A}")
    print(f"Боб выбрал базис: {basis_B}")

    # Создаем квантовую схему для Алисы
    qc_Alice = QuantumCircuit(num_qubits)

    # Подготавливаем кубиты Алисы в соответствии с их состояниями
    for idx, qubit in enumerate(qubits_A):
        QuantumKeyGeneration.prepare_qubit(qc_Alice, qubit, idx)

    # Измеряем кубиты Алисы в выбранном базисе
    QuantumKeyGeneration.measure_qubits(qc_Alice, "".join(basis_A), num_qubits)

    # Выводим квантовую схему Алисы
    print("Квантовая схема Алисы:")
    print(qc_Alice.draw())

    # Симуляция измерений Алисы
    result_Alice = QuantumKeyGeneration.simulate(qc_Alice)
    alice_results = list(result_Alice.keys())[
        0
    ]  # Результаты измерений Алисы (самый вероятный результат)

    # Создаем квантовую схему для Боба
    qc_Bob = QuantumCircuit(num_qubits)

    # Подготавливаем кубиты Боба в соответствии с их состояниями
    for idx, qubit in enumerate(qubits_B):
        QuantumKeyGeneration.prepare_qubit(qc_Bob, qubit, idx)

    # Измеряем кубиты Боба в выбранном базисе
    QuantumKeyGeneration.measure_qubits(qc_Bob, "".join(basis_B), num_qubits)

    # Выводим квантовую схему Боба
    print("Квантовая схема Боба:")
    print(qc_Bob.draw())

    # Симуляция измерений Боба
    result_Bob = QuantumKeyGeneration.simulate(qc_Bob)
    bob_results = list(result_Bob.keys())[
        0
    ]  # Результаты измерений Боба (самый вероятный результат)

    # Генерация общего ключа из результатов измерений, если базисы совпадают
    shared_key = QuantumKeyGeneration.extract_key(
        basis_A, basis_B, alice_results, bob_results
    )

    # Вывод результатов измерений для Алисы и Боба
    print(
        f"Результаты измерений Алисы: {QuantumKeyGeneration.simulate_and_get_key(qc_Alice, num_qubits)}"
    )
    print(
        f"Результаты измерений Боба: {QuantumKeyGeneration.simulate_and_get_key(qc_Bob, num_qubits)}"
    )

    # Алиса отправляет свои результаты Бобу по классическому каналу
    print("Алиса отправляет результаты измерений Бобу по классическому каналу.")
    if alice_results == bob_results:
        print("Результаты измерений совпадают.")
    else:
        print("Результаты измерений не совпадают.")

    # Проверка, использовали ли Алиса и Боб одинаковый базис
    if basis_A == basis_B:
        print("Алиса и Боб использовали одинаковый базис.")
    else:
        print("Алиса и Боб использовали разные базисы.")

    # Генерация случайного ответа Боба (для демонстрации процесса)
    answer = QuantumKeyGeneration.gen_answer_bob()
    # Боб отправляет свое решение
    print(f"Боб отправляет: {answer}")

    # Проверяем, какой базис использует Боб в зависимости от его ответа
    if answer == 1:
        print("Используется базис Алисы.")
    else:
        print("Используется противоположный базис Алисы.")

    # Алиса отправляет кубиты Бобу
    print("Алиса отправляет кубиты Бобу.")

    # Алиса и Боб генерируют общий ключ, используя согласованный базис
    print("Алиса и Боб генерируют ключ, используя согласованный базис.")
    print(f"Полученный ключ: {shared_key}")
