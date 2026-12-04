"""Small convenience pilot transcribed from verified CSV line windows, no student identifiers exported."""
import json,hashlib
from pathlib import Path
header='# Author   : REDACTED\n# Email    : REDACTED\n# Spire ID : REDACTED\n'
# (source range, task, verdict, exact source snippet). Rows from ProgFeed public CSV blob daee97263707d449b9f9df63691372efba048b60.
records=[
('1–25','hello.py test','wrong_answer','print("hello, world")'),
('1–25','hello.py test','accepted','# Author: REDACTED\n# Email: REDACTED\n# Spire ID: REDACTED\n\nprint("Hello, World!")'),
('1–25','hello.py test','wrong_answer','print(" hello, world")'),
('5000–5180','echo.py test','accepted',header+'\ns = input("Enter input: ")\nprint(s)'),
('5000–5180','ana.py test','wrong_answer',header+'a = input("Enter string: I")\nn = input("Enter interger: 2")\nprint(a * int(n), n, a * int(n))'),
('5000–5180','divide_apples.py test','wrong_answer','# Author   : REDACTED\n\n# Email    : REDACTED\n\n# Spire ID : REDACTED\n\na = input("Enter total apples: ")\n\nb = int(input("Enter number of baskets: "))\n\nprint(int(a) // int(b))\n\nprint(int(a) % int(b))'),
('20000–20180','delete_task() test','wrong_answer','def delete_task(to_do_list, task):\n    to_do_list.remove(task)\n    return f"Task successfully deleted. {len(to_do_list)} tasks remaining."'),
('20000–20180','move_task() test','wrong_answer','def move_task(to_do_list, from_index, to_index):\n    task = to_do_list.pop(from_index)\n    to_do_list.insert(to_index, task)\n    return f"Task \'{task}\' successfully moved to index {to_index}"'),
('20000–20180','add_task() test','accepted','def add_task(to_do_list, task):\n  to_do_list.append(task)\n  return f"Task successfully added. {len(to_do_list)} tasks remaining."\n  def delete_task(to_do_list, task):\n    to_do_list.remove(task)\n    return f"Task successfully deleted. {len(to_do_list)} tasks remaining."\n  def move_task(to_do_list, from_index, to_index):\n    task = to_do_list.pop(from_index)\n    to_do_list.insert(to_index, task)\n    return f"Task \'{task}\' successfully moved to index {to_index}"'),
('20000–20180','add_task() test','accepted','def add_task(to_do_list, task):\n  to_do_list.append(task)\n  num_tasks = len(to_do_list)\n  return f"Task successfully added. {num_tasks} tasks remaining."'),
('20000–20180','delete_task() test','accepted','def delete_task(to_do_list, task):\n    to_do_list.remove(task)\n    num_tasks = len(to_do_list)\n    return f"Task successfully deleted. {num_tasks} tasks remaining."'),
('20000–20180','move_task() test','accepted','def move_task(to_do_list, from_index, to_index):\n    task = to_do_list.pop(from_index)\n    to_do_list.insert(to_index, task)\n    return f"Task \'{task}\' successfully moved to index {to_index}"'),
('40000–40180','count_strings test','accepted','def count_strings(strings,n):\n    count = 0\n    for s in strings:\n        if len(s) >= n:\n            count += 1\n    return count'),
('40000–40180','is_prime() test','accepted','def is_prime(n):\n    if n < 2:\n     return False\n    i = 2\n    while i <= int(n**0.5):\n     if n % i == 0:\n      return False\n     i += 1\n    return True'),
('40000–40180','is_zigzag test','accepted','def is_zigzag(numbers):\n    if len(numbers) < 3:\n        return True\n    for i in range(1, len(numbers) - 1):\n        if not ((numbers [i] > numbers[i - 1] and numbers [i] > numbers [i + 1])or (numbers [i] < numbers[i - 1] and numbers [i] < numbers [i + 1])):\n            return False\n    return True'),
('40000–40180','count_strings test','accepted','def count_strings(strlist, n):\n    count = 0\n    for str in strlist:\n        if len(str) >= n:\n            count += 1\n    return count'),
('40000–40180','is_prime() test','accepted','def is_prime(n):\n    if n > 1:\n        div = 2\n        while div <= n ** 0.5:\n            if n % div == 0:\n                return(False)\n            div += 1\n        return(True)\n    else:\n        return(False)'),
('40000–40180','is_zigzag test','accepted','def is_zigzag(intlist):\n    if len(intlist) < 3:\n        return(True)\n    for int in range(1, len(intlist) - 1):\n        if not ((intlist[int] > intlist[int - 1] and intlist[int] > intlist[int + 1]) or (intlist[int] < intlist[int - 1] and intlist[int] < intlist[int + 1])):\n            return(False)\n    return(True)')]
if __name__=='__main__':
    rows=[dict(dataset='ProgFeed',task_id=t,submission_id=f'pilot-{i:02d}',language='Python',source=s,verdict=v,source_window=w,source_blob='daee97263707d449b9f9df63691372efba048b60') for i,(w,t,v,s) in enumerate(records,1)]
    Path('external_pilot.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows))
