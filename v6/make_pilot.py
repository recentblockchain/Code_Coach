"""Reconstruct V5 public redacted pilot; check Git blob hash before use."""
import json, hashlib
from pathlib import Path
h='# Author   : REDACTED\n# Email    : REDACTED\n# Spire ID : REDACTED\n'
move='def move_task(to_do_list, from_index, to_index):\n    task = to_do_list.pop(from_index)\n    to_do_list.insert(to_index, task)\n    return f"Task \'{task}\' successfully moved to index {to_index}"'
records=[
('hello.py test','wrong_answer','print("hello, world")'),
('hello.py test','accepted','# Author: REDACTED\n# Email: REDACTED\n# Spire ID: REDACTED\n\nprint("Hello, World!")'),
('hello.py test','wrong_answer','print(" hello, world")'),
('echo.py test','accepted',h+'\ns = input("Enter input: ")\nprint(s)'),
('ana.py test','wrong_answer',h+'a = input("Enter string: I")\nn = input("Enter interger: 2")\nprint(a * int(n), n, a * int(n))'),
('divide_apples.py test','wrong_answer','# Author   : REDACTED\n\n# Email    : REDACTED\n\n# Spire ID : REDACTED\n\na = input("Enter total apples: ")\n\nb = int(input("Enter number of baskets: "))\n\nprint(int(a) // int(b))\n\nprint(int(a) % int(b))'),
('delete_task() test','wrong_answer','def delete_task(to_do_list, task):\n    to_do_list.remove(task)\n    return f"Task successfully deleted. {len(to_do_list)} tasks remaining."'),
('move_task() test','wrong_answer',move),
('add_task() test','accepted','def add_task(to_do_list, task):\n  to_do_list.append(task)\n  return f"Task successfully added. {len(to_do_list)} tasks remaining."\n  def delete_task(to_do_list, task):\n    to_do_list.remove(task)\n    return f"Task successfully deleted. {len(to_do_list)} tasks remaining."\n  def move_task(to_do_list, from_index, to_index):\n    task = to_do_list.pop(from_index)\n    to_do_list.insert(to_index, task)\n    return f"Task \'{task}\' successfully moved to index {to_index}"'),
('add_task() test','accepted','def add_task(to_do_list, task):\n  to_do_list.append(task)\n  num_tasks = len(to_do_list)\n  return f"Task successfully added. {num_tasks} tasks remaining."'),
('delete_task() test','accepted','def delete_task(to_do_list, task):\n    to_do_list.remove(task)\n    num_tasks = len(to_do_list)\n    return f"Task successfully deleted. {num_tasks} tasks remaining."'),
('move_task() test','accepted',move),
('count_strings test','accepted','def count_strings(strings,n):\n    count = 0\n    for s in strings:\n        if len(s) >= n:\n            count += 1\n    return count'),
('is_prime() test','accepted','def is_prime(n):\n    if n < 2:\n     return False\n    i = 2\n    while i <= int(n**0.5):\n     if n % i == 0:\n      return False\n     i += 1\n    return True'),
('is_zigzag test','accepted','def is_zigzag(numbers):\n    if len(numbers) < 3:\n        return True\n    for i in range(1, len(numbers) - 1):\n        if not ((numbers [i] > numbers[i - 1] and numbers [i] > numbers [i + 1])or (numbers [i] < numbers[i - 1] and numbers [i] < numbers [i + 1])):\n            return False\n    return True'),
('count_strings test','accepted','def count_strings(strlist, n):\n    count = 0\n    for str in strlist:\n        if len(str) >= n:\n            count += 1\n    return count'),
('is_prime() test','accepted','def is_prime(n):\n    if n > 1:\n        div = 2\n        while div <= n ** 0.5:\n            if n % div == 0:\n                return(False)\n            div += 1\n        return(True)\n    else:\n        return(False)'),
('is_zigzag test','accepted','def is_zigzag(intlist):\n    if len(intlist) < 3:\n        return(True)\n    for int in range(1, len(intlist) - 1):\n        if not ((intlist[int] > intlist[int - 1] and intlist[int] > intlist[int + 1]) or (intlist[int] < intlist[int - 1] and intlist[int] < intlist[int + 1])):\n            return(False)\n    return(True)')]
BLOB='21e328166b3b9d3414d4924f6e729a99bb294bc7'
def git_hash(b): return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
def rebuild():
    rows=[dict(dataset='ProgFeed',task_id=t,submission_id=f'pilot-{i:02d}',language='Python',source=s,verdict=v,source_window='1–25' if i<=3 else '5000–5180' if i<=6 else '20000–20180' if i<=12 else '40000–40180',source_blob='daee97263707d449b9f9df63691372efba048b60') for i,(t,v,s) in enumerate(records,1)]
    b=''.join(json.dumps(r)+'\n' for r in rows).encode()
    assert git_hash(b)==BLOB,git_hash(b)
    Path(__file__).with_name('external_pilot.jsonl').write_bytes(b)
if __name__=='__main__': rebuild()
