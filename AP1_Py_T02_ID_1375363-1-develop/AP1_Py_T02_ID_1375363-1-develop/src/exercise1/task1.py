# -*- coding: utf-8 -*-
import os
import sys
import time
import math
import random
import multiprocessing
from queue import Empty

PHI = (1 + math.sqrt(5)) / 2
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def clear():
    os.system('cls' if os.name == 'nt' else 'clear')


class Question:
    def __init__(self, text):
        self.text = text
        self.words = text.split()
        self.correct_count = 0

    def probabilities(self):
        p, rem = [], 1.0
        for _ in range(len(self.words) - 1):
            p.append(rem / PHI)
            rem -= p[-1]
        p.append(rem)
        return p

    def student_pick(self, is_boy):
        p = self.probabilities()
        if not is_boy:
            p.reverse()
        return random.choices(self.words, weights=p)[0]

    def examiner_answers(self):
        idx = list(range(len(self.words)))
        chosen = [idx.pop(random.randrange(len(idx)))]
        while idx and random.random() < 1 / 3:
            chosen.append(idx.pop(random.randrange(len(idx))))
        return [self.words[i] for i in chosen]

    def __repr__(self):
        return self.text


class Student:
    def __init__(self, name, gender):
        self.name = name
        self.gender = gender
        self.status = "Очередь"
        self.finish_time = None

    @property
    def is_boy(self):
        return self.gender == "М"

    def __repr__(self):
        return self.name


class Examiner:
    def __init__(self, idx, name, gender):
        self.idx = idx
        self.name = name
        self.gender = gender
        self.current_student = "-"
        self.total = 0
        self.failed = 0
        self.work_time = 0.0

    @property
    def exam_range(self):
        n = len(self.name)
        return n - 1, n + 1

    def snapshot(self):
        return (self.name, self.current_student, self.total, self.failed, self.work_time)

    def __repr__(self):
        return self.name


def read_lines(fname):
    with open(os.path.join(BASE_DIR, fname), encoding="utf-8") as f:
        return list(filter(None, map(str.strip, f)))


def parse_person(line):
    parts = line.split()
    return parts[0], parts[1]


def load_examiners():
    def make(item):
        idx, (name, gender) = item
        return Examiner(idx, name, gender)
    return list(map(make, enumerate(map(parse_person, read_lines("examiners.txt")))))


def load_students():
    return list(map(lambda t: Student(t[0], t[1]),
                    map(parse_person, read_lines("students.txt"))))


def load_questions():
    return list(map(Question, read_lines("questions.txt")))


def table(headers, rows):
    if not rows:
        return ""
    w = [max(len(str(h)), *(len(str(r[i])) for r in rows)) for i, h in enumerate(headers)]
    edge = "+" + "+".join("-" * (x + 2) for x in w) + "+"
    head = "|" + "|".join(f" {h:^{w[i]}} " for i, h in enumerate(headers)) + "|"
    body = ["|" + "|".join(f" {str(r[i]):<{w[i]}} " for i in range(len(headers))) + "|" for r in rows]
    return "\n".join([edge, head, edge, *body, edge])


def examiner_process(examiner, queue, results, status, questions):
    t0 = time.time()
    lunch = False
    lo, hi = examiner.exam_range

    while True:
        try:
            st = queue.get(timeout=0.1)
        except Empty:
            break

        examiner.total += 1
        examiner.current_student = st.name
        examiner.work_time = time.time() - t0
        status[examiner.idx] = examiner.snapshot()

        time.sleep(random.uniform(lo, hi))

        correct = incorrect = 0
        asked = random.choices(questions, k=3)
        for q in asked:
            if q.student_pick(st.is_boy) in q.examiner_answers():
                correct += 1
                results.put(("correct", q.text))
            else:
                incorrect += 1

        roll = random.random()
        passed = (1 / 8 <= roll < 3 / 8) or (roll >= 3 / 8 and correct > incorrect)
        if not passed:
            examiner.failed += 1

        examiner.current_student = "-"
        examiner.work_time = time.time() - t0
        status[examiner.idx] = examiner.snapshot()
        results.put(("end", st.name, "Сдал" if passed else "Провалил", time.time()))

        if time.time() - t0 >= 30 and not lunch:
            time.sleep(random.uniform(12, 18))
            lunch = True
            examiner.work_time = time.time() - t0
            status[examiner.idx] = examiner.snapshot()

    examiner.work_time = time.time() - t0
    status[examiner.idx] = examiner.snapshot()


def main():
    examiners = load_examiners()
    students = load_students()
    questions = load_questions()

    n_students = len(students)
    by_name = {s.name: s for s in students}
    q_by_text = {q.text: q for q in questions}

    mgr = multiprocessing.Manager()
    status = mgr.dict()
    queue = multiprocessing.Queue()
    results = multiprocessing.Queue()

    for s in students:
        queue.put(s)

    for ex in examiners:
        status[ex.idx] = ex.snapshot()

    procs = [multiprocessing.Process(target=examiner_process,
                                     args=(ex, queue, results, status, questions))
             for ex in examiners]
    for p in procs:
        p.start()

    t_start = time.time()
    last_frame = None
    order = {"Очередь": 0, "Сдал": 1, "Провалил": 2}

    while any(p.is_alive() for p in procs) or not results.empty():
        while True:
            try:
                msg = results.get_nowait()
            except Empty:
                break
            if msg[0] == "correct":
                q_by_text[msg[1]].correct_count += 1
            elif msg[0] == "end":
                _, name, st, t = msg
                by_name[name].status = st
                by_name[name].finish_time = t - t_start

        st_rows = [[s.name, s.status] for s in sorted(students, key=lambda x: (order[x.status], x.name))]
        ex_rows = []
        for ex in examiners:
            name, cur, tot, fail, wt = status[ex.idx]
            ex_rows.append([name, cur, tot, fail, f"{wt:.2f}"])

        in_q = sum(1 for s in students if s.status == "Очередь")
        frame = (
            table(["Студент", "Статус"], st_rows) + "\n\n"
            + table(["Экзаменатор", "Текущий студент", "Всего студентов", "Завалил", "Время работы"], ex_rows)
            + "\n\n"
            + f"Осталось в очереди: {in_q} из {n_students}\n"
            + f"Время с момента начала экзамена: {time.time() - t_start:.2f}"
        )

        if frame != last_frame:
            clear()
            sys.stdout.write(frame + "\n")
            sys.stdout.flush()
            last_frame = frame

        time.sleep(0.1)

    total_time = time.time() - t_start
    for p in procs:
        p.join()

    st_final = [[s.name, s.status] for s in sorted(students, key=lambda x: (x.status != "Сдал", x.name))]

    ex_final = []
    best_rate, best_ex = 1.1, []
    for ex in examiners:
        _, _, tot, fail, wt = status[ex.idx]
        ex_final.append([ex.name, tot, fail, f"{wt:.2f}"])
        rate = fail / tot if tot else 0.0
        if rate < best_rate:
            best_rate, best_ex = rate, [ex.name]
        elif rate == best_rate:
            best_ex.append(ex.name)

    def fastest(status_filter):
        times = {s.name: s.finish_time for s in students
                 if s.status == status_filter and s.finish_time is not None}
        if not times:
            return ["Никто"]
        m = min(times.values())
        return [k for k, v in times.items() if v == m]

    max_q = max((q.correct_count for q in questions), default=0)
    best_q = [q.text for q in questions if q.correct_count == max_q] if max_q else ["Нет правильных ответов"]
    passed = sum(1 for s in students if s.status == "Сдал")
    verdict = "экзамен удался" if passed / n_students * 100 > 85 else "экзамен не удался"

    clear()
    final_frame = (
        table(["Студент", "Статус"], st_final) + "\n\n"
        + table(["Экзаменатор", "Всего студентов", "Завалил", "Время работы"], ex_final)
        + "\n\n"
        + f"Время с момента начала экзамена и до момента его завершения: {total_time:.2f}\n"
        + f"Имена лучших студентов: {', '.join(fastest('Сдал'))}\n"
        + f"Имена лучших экзаменаторов: {', '.join(best_ex)}\n"
        + f"Имена студентов, которых после экзамена отчислят: {', '.join(fastest('Провалил'))}\n"
        + f"Лучшие вопросы: {', '.join(best_q)}\n"
        + f"Вывод: {verdict}\n"
    )
    sys.stdout.write(final_frame)
    sys.stdout.flush()
    input("Нажмите Enter для выхода...")


if __name__ == "__main__":
    multiprocessing.freeze_support()
    main()