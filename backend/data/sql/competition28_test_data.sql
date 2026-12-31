-- 比赛 28（测试）的 20 道比赛题目、提交记录与排名测试数据（35 位用户）
delete from oj.submission where competition_id = 28;
delete from oj.competition_problem where competition_id = 28;
insert into oj.competition_problem (competition_id, problem_id, alias, score, submission_number, accepted_number)
values  (28, 1, 'A. 十个数排序', 100, 69, 35),
        (28, 2, 'B. 判断三角形形状', 100, 71, 35),
        (28, 3, 'C. 水仙花数', 100, 70, 35),
        (28, 4, 'D. 完全背包问题', 100, 67, 34),
        (28, 5, 'E. 十进制转八进制', 100, 65, 32),
        (28, 6, 'F. 奇偶位互换', 100, 60, 30),
        (28, 7, 'G. 求最大公约数和最小公倍数', 100, 55, 28),
        (28, 8, 'H. 删数问题', 100, 53, 26),
        (28, 9, 'I. 二维数组输出', 100, 48, 24),
        (28, 10, 'J. 数组元素的查找', 100, 43, 22),
        (28, 11, 'K. 第K小整数', 100, 41, 20),
        (28, 12, 'L. 斐波那契数列', 100, 36, 18),
        (28, 13, 'M. 素数判定', 100, 31, 16),
        (28, 14, 'N. 字符串反转', 100, 29, 14),
        (28, 15, 'O. 最大子段和', 100, 24, 12),
        (28, 16, 'P. 二分查找', 100, 19, 10),
        (28, 17, 'Q. 并查集入门', 100, 17, 8),
        (28, 18, 'R. 最短路径计数', 100, 12, 6),
        (28, 19, 'S. 二叉树遍历', 100, 7, 4),
        (28, 20, 'T. 括号匹配', 100, 5, 2);
insert into oj.submission (user_id, problem_id, code, language, submit_time, status, result, competition_id)
values  (1003, 1, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:53:36.000000', 'Wrong Answer', NULL, 28),
        (1018, 1, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:53:36.000000', 'Wrong Answer', NULL, 28),
        (1009, 1, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:54:00.000000', 'Wrong Answer', NULL, 28),
        (1024, 1, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:54:00.000000', 'Wrong Answer', NULL, 28),
        (1003, 1, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:54:18.000000', 'Wrong Answer', NULL, 28),
        (1008, 1, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:54:18.000000', 'Wrong Answer', NULL, 28),
        (1018, 1, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:54:18.000000', 'Wrong Answer', NULL, 28),
        (1023, 1, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:54:18.000000', 'Wrong Answer', NULL, 28),
        (4, 1, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:54:24.000000', 'Wrong Answer', NULL, 28),
        (1008, 2, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:54:24.000000', 'Wrong Answer', NULL, 28),
        (1015, 1, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:54:24.000000', 'Wrong Answer', NULL, 28),
        (1023, 2, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:54:24.000000', 'Wrong Answer', NULL, 28),
        (1030, 1, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:54:24.000000', 'Wrong Answer', NULL, 28),
        (3, 1, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:54:42.000000', 'Wrong Answer', NULL, 28),
        (1009, 1, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:54:42.000000', 'Wrong Answer', NULL, 28),
        (1014, 1, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:54:42.000000', 'Wrong Answer', NULL, 28),
        (1024, 1, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:54:42.000000', 'Wrong Answer', NULL, 28),
        (1029, 1, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:54:42.000000', 'Wrong Answer', NULL, 28),
        (3, 2, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:54:48.000000', 'Wrong Answer', NULL, 28),
        (1006, 1, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:54:48.000000', 'Wrong Answer', NULL, 28),
        (1014, 2, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:54:48.000000', 'Wrong Answer', NULL, 28),
        (1021, 1, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:54:48.000000', 'Wrong Answer', NULL, 28),
        (1029, 2, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:54:48.000000', 'Wrong Answer', NULL, 28),
        (2, 1, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:55:00.000000', 'Accepted', NULL, 28),
        (1003, 1, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:55:00.000000', 'Accepted', NULL, 28),
        (1008, 1, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:55:00.000000', 'Accepted', NULL, 28),
        (1013, 1, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:55:00.000000', 'Accepted', NULL, 28),
        (1018, 1, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:55:00.000000', 'Accepted', NULL, 28),
        (1023, 1, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:55:00.000000', 'Accepted', NULL, 28),
        (1028, 1, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:55:00.000000', 'Accepted', NULL, 28),
        (2, 2, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:06.000000', 'Wrong Answer', NULL, 28),
        (4, 1, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:06.000000', 'Wrong Answer', NULL, 28),
        (1005, 1, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:06.000000', 'Wrong Answer', NULL, 28),
        (1008, 2, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:06.000000', 'Wrong Answer', NULL, 28),
        (1013, 2, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:06.000000', 'Wrong Answer', NULL, 28),
        (1015, 1, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:06.000000', 'Wrong Answer', NULL, 28),
        (1020, 1, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:06.000000', 'Wrong Answer', NULL, 28),
        (1023, 2, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:06.000000', 'Wrong Answer', NULL, 28),
        (1028, 2, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:06.000000', 'Wrong Answer', NULL, 28),
        (1030, 1, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:06.000000', 'Wrong Answer', NULL, 28),
        (2, 3, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:12.000000', 'Wrong Answer', NULL, 28),
        (1005, 2, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:12.000000', 'Wrong Answer', NULL, 28),
        (1012, 1, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:12.000000', 'Wrong Answer', NULL, 28),
        (1013, 3, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:12.000000', 'Wrong Answer', NULL, 28),
        (1020, 2, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:12.000000', 'Wrong Answer', NULL, 28),
        (1027, 1, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:12.000000', 'Wrong Answer', NULL, 28),
        (1028, 3, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:12.000000', 'Wrong Answer', NULL, 28),
        (3, 1, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:55:24.000000', 'Accepted', NULL, 28),
        (1004, 1, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:55:24.000000', 'Accepted', NULL, 28),
        (1009, 1, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:55:24.000000', 'Accepted', NULL, 28),
        (1014, 1, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:55:24.000000', 'Accepted', NULL, 28),
        (1019, 1, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:55:24.000000', 'Accepted', NULL, 28),
        (1024, 1, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:55:24.000000', 'Accepted', NULL, 28),
        (1029, 1, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:55:24.000000', 'Accepted', NULL, 28),
        (3, 2, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:30.000000', 'Wrong Answer', NULL, 28),
        (1004, 2, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:30.000000', 'Wrong Answer', NULL, 28),
        (1006, 1, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:30.000000', 'Wrong Answer', NULL, 28),
        (1011, 1, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:30.000000', 'Wrong Answer', NULL, 28),
        (1014, 2, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:30.000000', 'Wrong Answer', NULL, 28),
        (1019, 2, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:30.000000', 'Wrong Answer', NULL, 28),
        (1021, 1, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:30.000000', 'Wrong Answer', NULL, 28),
        (1026, 1, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:30.000000', 'Wrong Answer', NULL, 28),
        (1029, 2, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:30.000000', 'Wrong Answer', NULL, 28),
        (1004, 3, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:36.000000', 'Wrong Answer', NULL, 28),
        (1011, 2, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:36.000000', 'Wrong Answer', NULL, 28),
        (1019, 3, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:36.000000', 'Wrong Answer', NULL, 28),
        (1026, 2, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:36.000000', 'Wrong Answer', NULL, 28),
        (2, 2, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:55:48.000000', 'Accepted', NULL, 28),
        (4, 1, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:55:48.000000', 'Accepted', NULL, 28),
        (1003, 2, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:55:48.000000', 'Accepted', NULL, 28),
        (1005, 1, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:55:48.000000', 'Accepted', NULL, 28),
        (1008, 2, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:55:48.000000', 'Accepted', NULL, 28),
        (1010, 1, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:55:48.000000', 'Accepted', NULL, 28),
        (1013, 2, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:55:48.000000', 'Accepted', NULL, 28),
        (1015, 1, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:55:48.000000', 'Accepted', NULL, 28),
        (1018, 2, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:55:48.000000', 'Accepted', NULL, 28),
        (1020, 1, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:55:48.000000', 'Accepted', NULL, 28),
        (1023, 2, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:55:48.000000', 'Accepted', NULL, 28),
        (1025, 1, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:55:48.000000', 'Accepted', NULL, 28),
        (1028, 2, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:55:48.000000', 'Accepted', NULL, 28),
        (1030, 1, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:55:48.000000', 'Accepted', NULL, 28),
        (2, 3, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:54.000000', 'Wrong Answer', NULL, 28),
        (1002, 1, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:54.000000', 'Wrong Answer', NULL, 28),
        (1003, 3, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:54.000000', 'Wrong Answer', NULL, 28),
        (1005, 2, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:54.000000', 'Wrong Answer', NULL, 28),
        (1010, 2, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:54.000000', 'Wrong Answer', NULL, 28),
        (1012, 1, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:54.000000', 'Wrong Answer', NULL, 28),
        (1013, 3, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:54.000000', 'Wrong Answer', NULL, 28),
        (1017, 1, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:54.000000', 'Wrong Answer', NULL, 28),
        (1018, 3, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:54.000000', 'Wrong Answer', NULL, 28),
        (1020, 2, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:54.000000', 'Wrong Answer', NULL, 28),
        (1025, 2, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:54.000000', 'Wrong Answer', NULL, 28),
        (1027, 1, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:54.000000', 'Wrong Answer', NULL, 28),
        (1028, 3, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:54.000000', 'Wrong Answer', NULL, 28),
        (1032, 1, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:55:54.000000', 'Wrong Answer', NULL, 28),
        (1002, 2, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:00.000000', 'Wrong Answer', NULL, 28),
        (1003, 4, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:00.000000', 'Wrong Answer', NULL, 28),
        (1010, 3, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:00.000000', 'Wrong Answer', NULL, 28),
        (1017, 2, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:00.000000', 'Wrong Answer', NULL, 28),
        (1018, 4, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:00.000000', 'Wrong Answer', NULL, 28),
        (1025, 3, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:00.000000', 'Wrong Answer', NULL, 28),
        (1032, 2, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:00.000000', 'Wrong Answer', NULL, 28),
        (3, 2, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:56:12.000000', 'Accepted', NULL, 28),
        (5, 1, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:56:12.000000', 'Accepted', NULL, 28),
        (1004, 2, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:56:12.000000', 'Accepted', NULL, 28),
        (1006, 1, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:56:12.000000', 'Accepted', NULL, 28),
        (1009, 2, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:56:12.000000', 'Accepted', NULL, 28),
        (1011, 1, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:56:12.000000', 'Accepted', NULL, 28),
        (1014, 2, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:56:12.000000', 'Accepted', NULL, 28),
        (1016, 1, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:56:12.000000', 'Accepted', NULL, 28),
        (1019, 2, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:56:12.000000', 'Accepted', NULL, 28),
        (1021, 1, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:56:12.000000', 'Accepted', NULL, 28),
        (1024, 2, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:56:12.000000', 'Accepted', NULL, 28),
        (1026, 1, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:56:12.000000', 'Accepted', NULL, 28),
        (1029, 2, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:56:12.000000', 'Accepted', NULL, 28),
        (1031, 1, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:56:12.000000', 'Accepted', NULL, 28),
        (5, 2, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:18.000000', 'Wrong Answer', NULL, 28),
        (1004, 3, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:18.000000', 'Wrong Answer', NULL, 28),
        (1009, 3, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:18.000000', 'Wrong Answer', NULL, 28),
        (1011, 2, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:18.000000', 'Wrong Answer', NULL, 28),
        (1016, 2, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:18.000000', 'Wrong Answer', NULL, 28),
        (1019, 3, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:18.000000', 'Wrong Answer', NULL, 28),
        (1024, 3, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:18.000000', 'Wrong Answer', NULL, 28),
        (1026, 2, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:18.000000', 'Wrong Answer', NULL, 28),
        (1031, 2, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:18.000000', 'Wrong Answer', NULL, 28),
        (5, 3, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:24.000000', 'Wrong Answer', NULL, 28),
        (1009, 4, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:24.000000', 'Wrong Answer', NULL, 28),
        (1016, 3, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:24.000000', 'Wrong Answer', NULL, 28),
        (1024, 4, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:24.000000', 'Wrong Answer', NULL, 28),
        (1031, 3, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:24.000000', 'Wrong Answer', NULL, 28),
        (2, 3, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:56:36.000000', 'Accepted', NULL, 28),
        (4, 2, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:56:36.000000', 'Accepted', NULL, 28),
        (1002, 1, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:56:36.000000', 'Accepted', NULL, 28),
        (1003, 3, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:56:36.000000', 'Accepted', NULL, 28),
        (1005, 2, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:56:36.000000', 'Accepted', NULL, 28),
        (1007, 1, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:56:36.000000', 'Accepted', NULL, 28),
        (1008, 3, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:56:36.000000', 'Accepted', NULL, 28),
        (1010, 2, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:56:36.000000', 'Accepted', NULL, 28),
        (1012, 1, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:56:36.000000', 'Accepted', NULL, 28),
        (1013, 3, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:56:36.000000', 'Accepted', NULL, 28),
        (1015, 2, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:56:36.000000', 'Accepted', NULL, 28),
        (1017, 1, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:56:36.000000', 'Accepted', NULL, 28),
        (1018, 3, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:56:36.000000', 'Accepted', NULL, 28),
        (1020, 2, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:56:36.000000', 'Accepted', NULL, 28),
        (1022, 1, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:56:36.000000', 'Accepted', NULL, 28),
        (1023, 3, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:56:36.000000', 'Accepted', NULL, 28),
        (1025, 2, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:56:36.000000', 'Accepted', NULL, 28),
        (1027, 1, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:56:36.000000', 'Accepted', NULL, 28),
        (1028, 3, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:56:36.000000', 'Accepted', NULL, 28),
        (1030, 2, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:56:36.000000', 'Accepted', NULL, 28),
        (1032, 1, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:56:36.000000', 'Accepted', NULL, 28),
        (4, 3, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:42.000000', 'Wrong Answer', NULL, 28),
        (1002, 2, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:42.000000', 'Wrong Answer', NULL, 28),
        (1003, 4, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:42.000000', 'Wrong Answer', NULL, 28),
        (1007, 2, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:42.000000', 'Wrong Answer', NULL, 28),
        (1008, 4, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:42.000000', 'Wrong Answer', NULL, 28),
        (1010, 3, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:42.000000', 'Wrong Answer', NULL, 28),
        (1015, 3, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:42.000000', 'Wrong Answer', NULL, 28),
        (1017, 2, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:42.000000', 'Wrong Answer', NULL, 28),
        (1018, 4, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:42.000000', 'Wrong Answer', NULL, 28),
        (1022, 2, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:42.000000', 'Wrong Answer', NULL, 28),
        (1023, 4, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:42.000000', 'Wrong Answer', NULL, 28),
        (1025, 3, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:42.000000', 'Wrong Answer', NULL, 28),
        (1030, 3, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:42.000000', 'Wrong Answer', NULL, 28),
        (1032, 2, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:42.000000', 'Wrong Answer', NULL, 28),
        (4, 4, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:48.000000', 'Wrong Answer', NULL, 28),
        (1007, 3, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:48.000000', 'Wrong Answer', NULL, 28),
        (1008, 5, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:48.000000', 'Wrong Answer', NULL, 28),
        (1015, 4, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:48.000000', 'Wrong Answer', NULL, 28),
        (1022, 3, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:48.000000', 'Wrong Answer', NULL, 28),
        (1023, 5, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:48.000000', 'Wrong Answer', NULL, 28),
        (1030, 4, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:56:48.000000', 'Wrong Answer', NULL, 28),
        (3, 3, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:00.000000', 'Accepted', NULL, 28),
        (5, 2, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:00.000000', 'Accepted', NULL, 28),
        (1004, 3, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:00.000000', 'Accepted', NULL, 28),
        (1006, 2, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:00.000000', 'Accepted', NULL, 28),
        (1009, 3, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:00.000000', 'Accepted', NULL, 28),
        (1011, 2, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:00.000000', 'Accepted', NULL, 28),
        (1014, 3, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:00.000000', 'Accepted', NULL, 28),
        (1016, 2, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:00.000000', 'Accepted', NULL, 28),
        (1019, 3, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:00.000000', 'Accepted', NULL, 28),
        (1021, 2, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:00.000000', 'Accepted', NULL, 28),
        (1024, 3, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:00.000000', 'Accepted', NULL, 28),
        (1026, 2, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:00.000000', 'Accepted', NULL, 28),
        (1029, 3, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:00.000000', 'Accepted', NULL, 28),
        (1031, 2, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:00.000000', 'Accepted', NULL, 28),
        (3, 4, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:06.000000', 'Wrong Answer', NULL, 28),
        (5, 3, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:06.000000', 'Wrong Answer', NULL, 28),
        (1006, 3, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:06.000000', 'Wrong Answer', NULL, 28),
        (1009, 4, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:06.000000', 'Wrong Answer', NULL, 28),
        (1014, 4, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:06.000000', 'Wrong Answer', NULL, 28),
        (1016, 3, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:06.000000', 'Wrong Answer', NULL, 28),
        (1021, 3, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:06.000000', 'Wrong Answer', NULL, 28),
        (1024, 4, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:06.000000', 'Wrong Answer', NULL, 28),
        (1029, 4, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:06.000000', 'Wrong Answer', NULL, 28),
        (1031, 3, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:06.000000', 'Wrong Answer', NULL, 28),
        (3, 5, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:12.000000', 'Wrong Answer', NULL, 28),
        (1006, 4, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:12.000000', 'Wrong Answer', NULL, 28),
        (1014, 5, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:12.000000', 'Wrong Answer', NULL, 28),
        (1021, 4, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:12.000000', 'Wrong Answer', NULL, 28),
        (1029, 5, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:12.000000', 'Wrong Answer', NULL, 28),
        (2, 4, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:24.000000', 'Accepted', NULL, 28),
        (4, 3, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:24.000000', 'Accepted', NULL, 28),
        (1002, 2, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:24.000000', 'Accepted', NULL, 28),
        (1003, 4, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:24.000000', 'Accepted', NULL, 28),
        (1005, 3, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:24.000000', 'Accepted', NULL, 28),
        (1007, 2, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:24.000000', 'Accepted', NULL, 28),
        (1008, 4, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:24.000000', 'Accepted', NULL, 28),
        (1010, 3, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:24.000000', 'Accepted', NULL, 28),
        (1012, 2, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:24.000000', 'Accepted', NULL, 28),
        (1013, 4, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:24.000000', 'Accepted', NULL, 28),
        (1015, 3, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:24.000000', 'Accepted', NULL, 28),
        (1017, 2, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:24.000000', 'Accepted', NULL, 28),
        (1018, 4, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:24.000000', 'Accepted', NULL, 28),
        (1020, 3, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:24.000000', 'Accepted', NULL, 28),
        (1022, 2, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:24.000000', 'Accepted', NULL, 28),
        (1023, 4, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:24.000000', 'Accepted', NULL, 28),
        (1025, 3, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:24.000000', 'Accepted', NULL, 28),
        (1027, 2, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:24.000000', 'Accepted', NULL, 28),
        (1028, 4, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:24.000000', 'Accepted', NULL, 28),
        (1030, 3, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:24.000000', 'Accepted', NULL, 28),
        (1032, 2, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:24.000000', 'Accepted', NULL, 28),
        (2, 5, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:30.000000', 'Wrong Answer', NULL, 28),
        (4, 4, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:30.000000', 'Wrong Answer', NULL, 28),
        (1005, 4, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:30.000000', 'Wrong Answer', NULL, 28),
        (1007, 3, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:30.000000', 'Wrong Answer', NULL, 28),
        (1008, 5, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:30.000000', 'Wrong Answer', NULL, 28),
        (1012, 3, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:30.000000', 'Wrong Answer', NULL, 28),
        (1013, 5, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:30.000000', 'Wrong Answer', NULL, 28),
        (1015, 4, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:30.000000', 'Wrong Answer', NULL, 28),
        (1020, 4, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:30.000000', 'Wrong Answer', NULL, 28),
        (1022, 3, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:30.000000', 'Wrong Answer', NULL, 28),
        (1023, 5, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:30.000000', 'Wrong Answer', NULL, 28),
        (1027, 3, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:30.000000', 'Wrong Answer', NULL, 28),
        (1028, 5, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:30.000000', 'Wrong Answer', NULL, 28),
        (1030, 4, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:30.000000', 'Wrong Answer', NULL, 28),
        (2, 6, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:36.000000', 'Wrong Answer', NULL, 28),
        (1005, 5, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:36.000000', 'Wrong Answer', NULL, 28),
        (1012, 4, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:36.000000', 'Wrong Answer', NULL, 28),
        (1013, 6, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:36.000000', 'Wrong Answer', NULL, 28),
        (1020, 5, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:36.000000', 'Wrong Answer', NULL, 28),
        (1027, 4, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:36.000000', 'Wrong Answer', NULL, 28),
        (3, 4, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:48.000000', 'Accepted', NULL, 28),
        (5, 3, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:48.000000', 'Accepted', NULL, 28),
        (1004, 4, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:48.000000', 'Accepted', NULL, 28),
        (1006, 3, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:48.000000', 'Accepted', NULL, 28),
        (1009, 4, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:48.000000', 'Accepted', NULL, 28),
        (1011, 3, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:48.000000', 'Accepted', NULL, 28),
        (1014, 4, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:48.000000', 'Accepted', NULL, 28),
        (1016, 3, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:48.000000', 'Accepted', NULL, 28),
        (1019, 4, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:48.000000', 'Accepted', NULL, 28),
        (1021, 3, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:48.000000', 'Accepted', NULL, 28),
        (1024, 4, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:48.000000', 'Accepted', NULL, 28),
        (1026, 3, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:48.000000', 'Accepted', NULL, 28),
        (1029, 4, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:48.000000', 'Accepted', NULL, 28),
        (1031, 3, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:57:48.000000', 'Accepted', NULL, 28),
        (3, 5, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:54.000000', 'Wrong Answer', NULL, 28),
        (1004, 5, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:54.000000', 'Wrong Answer', NULL, 28),
        (1006, 4, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:54.000000', 'Wrong Answer', NULL, 28),
        (1011, 4, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:54.000000', 'Wrong Answer', NULL, 28),
        (1014, 5, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:54.000000', 'Wrong Answer', NULL, 28),
        (1019, 5, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:54.000000', 'Wrong Answer', NULL, 28),
        (1021, 4, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:54.000000', 'Wrong Answer', NULL, 28),
        (1026, 4, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:54.000000', 'Wrong Answer', NULL, 28),
        (1029, 5, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:57:54.000000', 'Wrong Answer', NULL, 28),
        (1004, 6, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:58:00.000000', 'Wrong Answer', NULL, 28),
        (1011, 5, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:58:00.000000', 'Wrong Answer', NULL, 28),
        (1019, 6, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:58:00.000000', 'Wrong Answer', NULL, 28),
        (1026, 5, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:58:00.000000', 'Wrong Answer', NULL, 28),
        (2, 5, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:58:12.000000', 'Accepted', NULL, 28),
        (4, 4, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:58:12.000000', 'Accepted', NULL, 28),
        (1002, 3, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:58:12.000000', 'Accepted', NULL, 28),
        (1003, 5, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:58:12.000000', 'Accepted', NULL, 28),
        (1005, 4, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:58:12.000000', 'Accepted', NULL, 28),
        (1007, 3, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:58:12.000000', 'Accepted', NULL, 28),
        (1008, 5, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:58:12.000000', 'Accepted', NULL, 28),
        (1010, 4, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:58:12.000000', 'Accepted', NULL, 28),
        (1012, 3, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:58:12.000000', 'Accepted', NULL, 28),
        (1013, 5, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:58:12.000000', 'Accepted', NULL, 28),
        (1015, 4, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:58:12.000000', 'Accepted', NULL, 28),
        (1017, 3, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:58:12.000000', 'Accepted', NULL, 28),
        (1018, 5, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:58:12.000000', 'Accepted', NULL, 28),
        (1020, 4, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:58:12.000000', 'Accepted', NULL, 28),
        (1022, 3, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:58:12.000000', 'Accepted', NULL, 28),
        (1023, 5, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:58:12.000000', 'Accepted', NULL, 28),
        (1025, 4, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:58:12.000000', 'Accepted', NULL, 28),
        (1027, 3, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:58:12.000000', 'Accepted', NULL, 28),
        (1028, 5, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:58:12.000000', 'Accepted', NULL, 28),
        (1030, 4, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:58:12.000000', 'Accepted', NULL, 28),
        (1032, 3, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:58:12.000000', 'Accepted', NULL, 28),
        (2, 6, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:58:18.000000', 'Wrong Answer', NULL, 28),
        (1002, 4, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:58:18.000000', 'Wrong Answer', NULL, 28),
        (1003, 6, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:58:18.000000', 'Wrong Answer', NULL, 28),
        (1005, 5, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:58:18.000000', 'Wrong Answer', NULL, 28),
        (1010, 5, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:58:18.000000', 'Wrong Answer', NULL, 28),
        (1012, 4, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:58:18.000000', 'Wrong Answer', NULL, 28),
        (1013, 6, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:58:18.000000', 'Wrong Answer', NULL, 28),
        (1017, 4, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:58:18.000000', 'Wrong Answer', NULL, 28),
        (1018, 6, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:58:18.000000', 'Wrong Answer', NULL, 28),
        (1020, 5, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:58:18.000000', 'Wrong Answer', NULL, 28),
        (1025, 5, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:58:18.000000', 'Wrong Answer', NULL, 28),
        (1027, 4, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:58:18.000000', 'Wrong Answer', NULL, 28),
        (1002, 5, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:58:24.000000', 'Wrong Answer', NULL, 28),
        (1003, 7, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:58:24.000000', 'Wrong Answer', NULL, 28),
        (1010, 6, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:58:24.000000', 'Wrong Answer', NULL, 28),
        (1017, 5, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:58:24.000000', 'Wrong Answer', NULL, 28),
        (1018, 7, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:58:24.000000', 'Wrong Answer', NULL, 28),
        (1025, 6, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:58:24.000000', 'Wrong Answer', NULL, 28),
        (3, 5, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:58:36.000000', 'Accepted', NULL, 28),
        (5, 4, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:58:36.000000', 'Accepted', NULL, 28),
        (1004, 5, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:58:36.000000', 'Accepted', NULL, 28),
        (1006, 4, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:58:36.000000', 'Accepted', NULL, 28),
        (1009, 5, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:58:36.000000', 'Accepted', NULL, 28),
        (1011, 4, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:58:36.000000', 'Accepted', NULL, 28),
        (1014, 5, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:58:36.000000', 'Accepted', NULL, 28),
        (1016, 4, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:58:36.000000', 'Accepted', NULL, 28),
        (1019, 5, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:58:36.000000', 'Accepted', NULL, 28),
        (1021, 4, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:58:36.000000', 'Accepted', NULL, 28),
        (1024, 5, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:58:36.000000', 'Accepted', NULL, 28),
        (1026, 4, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:58:36.000000', 'Accepted', NULL, 28),
        (1029, 5, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:58:36.000000', 'Accepted', NULL, 28),
        (1031, 4, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:58:36.000000', 'Accepted', NULL, 28),
        (5, 5, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:58:42.000000', 'Wrong Answer', NULL, 28),
        (1004, 6, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:58:42.000000', 'Wrong Answer', NULL, 28),
        (1009, 6, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:58:42.000000', 'Wrong Answer', NULL, 28),
        (1011, 5, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:58:42.000000', 'Wrong Answer', NULL, 28),
        (1016, 5, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:58:42.000000', 'Wrong Answer', NULL, 28),
        (1019, 6, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:58:42.000000', 'Wrong Answer', NULL, 28),
        (1024, 6, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:58:42.000000', 'Wrong Answer', NULL, 28),
        (1026, 5, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:58:42.000000', 'Wrong Answer', NULL, 28),
        (5, 6, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:58:48.000000', 'Wrong Answer', NULL, 28),
        (1009, 7, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:58:48.000000', 'Wrong Answer', NULL, 28),
        (1016, 6, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:58:48.000000', 'Wrong Answer', NULL, 28),
        (1024, 7, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:58:48.000000', 'Wrong Answer', NULL, 28),
        (2, 6, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:00.000000', 'Accepted', NULL, 28),
        (4, 5, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:00.000000', 'Accepted', NULL, 28),
        (1002, 4, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:00.000000', 'Accepted', NULL, 28),
        (1003, 6, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:00.000000', 'Accepted', NULL, 28),
        (1005, 5, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:00.000000', 'Accepted', NULL, 28),
        (1007, 4, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:00.000000', 'Accepted', NULL, 28),
        (1008, 6, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:00.000000', 'Accepted', NULL, 28),
        (1010, 5, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:00.000000', 'Accepted', NULL, 28),
        (1012, 4, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:00.000000', 'Accepted', NULL, 28),
        (1013, 6, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:00.000000', 'Accepted', NULL, 28),
        (1015, 5, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:00.000000', 'Accepted', NULL, 28),
        (1017, 4, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:00.000000', 'Accepted', NULL, 28),
        (1018, 6, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:00.000000', 'Accepted', NULL, 28),
        (1020, 5, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:00.000000', 'Accepted', NULL, 28),
        (1022, 4, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:00.000000', 'Accepted', NULL, 28),
        (1023, 6, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:00.000000', 'Accepted', NULL, 28),
        (1025, 5, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:00.000000', 'Accepted', NULL, 28),
        (1027, 4, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:00.000000', 'Accepted', NULL, 28),
        (4, 6, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:06.000000', 'Wrong Answer', NULL, 28),
        (1002, 5, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:06.000000', 'Wrong Answer', NULL, 28),
        (1003, 7, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:06.000000', 'Wrong Answer', NULL, 28),
        (1007, 5, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:06.000000', 'Wrong Answer', NULL, 28),
        (1008, 7, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:06.000000', 'Wrong Answer', NULL, 28),
        (1010, 6, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:06.000000', 'Wrong Answer', NULL, 28),
        (1015, 6, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:06.000000', 'Wrong Answer', NULL, 28),
        (1017, 5, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:06.000000', 'Wrong Answer', NULL, 28),
        (1018, 7, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:06.000000', 'Wrong Answer', NULL, 28),
        (1022, 5, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:06.000000', 'Wrong Answer', NULL, 28),
        (1023, 7, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:06.000000', 'Wrong Answer', NULL, 28),
        (1025, 6, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:06.000000', 'Wrong Answer', NULL, 28),
        (4, 7, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:12.000000', 'Wrong Answer', NULL, 28),
        (1007, 6, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:12.000000', 'Wrong Answer', NULL, 28),
        (1008, 8, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:12.000000', 'Wrong Answer', NULL, 28),
        (1015, 7, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:12.000000', 'Wrong Answer', NULL, 28),
        (1022, 6, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:12.000000', 'Wrong Answer', NULL, 28),
        (1023, 8, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:12.000000', 'Wrong Answer', NULL, 28),
        (3, 6, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:24.000000', 'Accepted', NULL, 28),
        (5, 5, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:24.000000', 'Accepted', NULL, 28),
        (1004, 6, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:24.000000', 'Accepted', NULL, 28),
        (1006, 5, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:24.000000', 'Accepted', NULL, 28),
        (1009, 6, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:24.000000', 'Accepted', NULL, 28),
        (1011, 5, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:24.000000', 'Accepted', NULL, 28),
        (1014, 6, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:24.000000', 'Accepted', NULL, 28),
        (1016, 5, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:24.000000', 'Accepted', NULL, 28),
        (1019, 6, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:24.000000', 'Accepted', NULL, 28),
        (1021, 5, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:24.000000', 'Accepted', NULL, 28),
        (1024, 6, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:24.000000', 'Accepted', NULL, 28),
        (1026, 5, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:24.000000', 'Accepted', NULL, 28),
        (3, 7, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:30.000000', 'Wrong Answer', NULL, 28),
        (5, 6, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:30.000000', 'Wrong Answer', NULL, 28),
        (1006, 6, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:30.000000', 'Wrong Answer', NULL, 28),
        (1009, 7, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:30.000000', 'Wrong Answer', NULL, 28),
        (1014, 7, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:30.000000', 'Wrong Answer', NULL, 28),
        (1016, 6, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:30.000000', 'Wrong Answer', NULL, 28),
        (1021, 6, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:30.000000', 'Wrong Answer', NULL, 28),
        (1024, 7, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:30.000000', 'Wrong Answer', NULL, 28),
        (3, 8, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:36.000000', 'Wrong Answer', NULL, 28),
        (1006, 7, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:36.000000', 'Wrong Answer', NULL, 28),
        (1014, 8, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:36.000000', 'Wrong Answer', NULL, 28),
        (1021, 7, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:36.000000', 'Wrong Answer', NULL, 28),
        (2, 7, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:48.000000', 'Accepted', NULL, 28),
        (4, 6, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:48.000000', 'Accepted', NULL, 28),
        (1002, 5, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:48.000000', 'Accepted', NULL, 28),
        (1003, 7, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:48.000000', 'Accepted', NULL, 28),
        (1005, 6, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:48.000000', 'Accepted', NULL, 28),
        (1007, 5, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:48.000000', 'Accepted', NULL, 28),
        (1008, 7, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:48.000000', 'Accepted', NULL, 28),
        (1010, 6, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:48.000000', 'Accepted', NULL, 28),
        (1012, 5, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:48.000000', 'Accepted', NULL, 28),
        (1013, 7, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:48.000000', 'Accepted', NULL, 28),
        (1015, 6, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:48.000000', 'Accepted', NULL, 28),
        (1017, 5, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:48.000000', 'Accepted', NULL, 28),
        (1018, 7, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:48.000000', 'Accepted', NULL, 28),
        (1020, 6, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:48.000000', 'Accepted', NULL, 28),
        (1022, 5, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:48.000000', 'Accepted', NULL, 28),
        (1023, 7, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:48.000000', 'Accepted', NULL, 28),
        (1025, 6, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:48.000000', 'Accepted', NULL, 28),
        (1027, 5, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 12:59:48.000000', 'Accepted', NULL, 28),
        (2, 8, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:54.000000', 'Wrong Answer', NULL, 28),
        (4, 7, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:54.000000', 'Wrong Answer', NULL, 28),
        (1005, 7, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:54.000000', 'Wrong Answer', NULL, 28),
        (1007, 6, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:54.000000', 'Wrong Answer', NULL, 28),
        (1008, 8, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:54.000000', 'Wrong Answer', NULL, 28),
        (1012, 6, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:54.000000', 'Wrong Answer', NULL, 28),
        (1013, 8, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:54.000000', 'Wrong Answer', NULL, 28),
        (1015, 7, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:54.000000', 'Wrong Answer', NULL, 28),
        (1020, 7, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:54.000000', 'Wrong Answer', NULL, 28),
        (1022, 6, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:54.000000', 'Wrong Answer', NULL, 28),
        (1023, 8, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:54.000000', 'Wrong Answer', NULL, 28),
        (1027, 6, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 12:59:54.000000', 'Wrong Answer', NULL, 28),
        (2, 9, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:00:00.000000', 'Wrong Answer', NULL, 28),
        (1005, 8, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:00:00.000000', 'Wrong Answer', NULL, 28),
        (1012, 7, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:00:00.000000', 'Wrong Answer', NULL, 28),
        (1013, 9, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:00:00.000000', 'Wrong Answer', NULL, 28),
        (1020, 8, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:00:00.000000', 'Wrong Answer', NULL, 28),
        (3, 7, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:00:12.000000', 'Accepted', NULL, 28),
        (5, 6, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:00:12.000000', 'Accepted', NULL, 28),
        (1004, 7, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:00:12.000000', 'Accepted', NULL, 28),
        (1006, 6, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:00:12.000000', 'Accepted', NULL, 28),
        (1009, 7, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:00:12.000000', 'Accepted', NULL, 28),
        (1011, 6, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:00:12.000000', 'Accepted', NULL, 28),
        (1014, 7, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:00:12.000000', 'Accepted', NULL, 28),
        (1016, 6, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:00:12.000000', 'Accepted', NULL, 28),
        (1019, 7, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:00:12.000000', 'Accepted', NULL, 28),
        (1021, 6, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:00:12.000000', 'Accepted', NULL, 28),
        (1024, 7, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:00:12.000000', 'Accepted', NULL, 28),
        (1026, 6, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:00:12.000000', 'Accepted', NULL, 28),
        (3, 8, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:00:18.000000', 'Wrong Answer', NULL, 28),
        (1004, 8, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:00:18.000000', 'Wrong Answer', NULL, 28),
        (1006, 7, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:00:18.000000', 'Wrong Answer', NULL, 28),
        (1011, 7, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:00:18.000000', 'Wrong Answer', NULL, 28),
        (1014, 8, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:00:18.000000', 'Wrong Answer', NULL, 28),
        (1019, 8, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:00:18.000000', 'Wrong Answer', NULL, 28),
        (1021, 7, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:00:18.000000', 'Wrong Answer', NULL, 28),
        (1004, 9, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:00:24.000000', 'Wrong Answer', NULL, 28),
        (1011, 8, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:00:24.000000', 'Wrong Answer', NULL, 28),
        (1019, 9, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:00:24.000000', 'Wrong Answer', NULL, 28),
        (2, 8, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:00:36.000000', 'Accepted', NULL, 28),
        (4, 7, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:00:36.000000', 'Accepted', NULL, 28),
        (1002, 6, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:00:36.000000', 'Accepted', NULL, 28),
        (1003, 8, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:00:36.000000', 'Accepted', NULL, 28),
        (1005, 7, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:00:36.000000', 'Accepted', NULL, 28),
        (1007, 6, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:00:36.000000', 'Accepted', NULL, 28),
        (1008, 8, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:00:36.000000', 'Accepted', NULL, 28),
        (1010, 7, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:00:36.000000', 'Accepted', NULL, 28),
        (1012, 6, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:00:36.000000', 'Accepted', NULL, 28),
        (1013, 8, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:00:36.000000', 'Accepted', NULL, 28),
        (1015, 7, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:00:36.000000', 'Accepted', NULL, 28),
        (1017, 6, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:00:36.000000', 'Accepted', NULL, 28),
        (1018, 8, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:00:36.000000', 'Accepted', NULL, 28),
        (1020, 7, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:00:36.000000', 'Accepted', NULL, 28),
        (1022, 6, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:00:36.000000', 'Accepted', NULL, 28),
        (1023, 8, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:00:36.000000', 'Accepted', NULL, 28),
        (1025, 7, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:00:36.000000', 'Accepted', NULL, 28),
        (1027, 6, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:00:36.000000', 'Accepted', NULL, 28),
        (2, 9, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:00:42.000000', 'Wrong Answer', NULL, 28),
        (1002, 7, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:00:42.000000', 'Wrong Answer', NULL, 28),
        (1003, 9, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:00:42.000000', 'Wrong Answer', NULL, 28),
        (1005, 8, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:00:42.000000', 'Wrong Answer', NULL, 28),
        (1010, 8, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:00:42.000000', 'Wrong Answer', NULL, 28),
        (1012, 7, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:00:42.000000', 'Wrong Answer', NULL, 28),
        (1013, 9, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:00:42.000000', 'Wrong Answer', NULL, 28),
        (1017, 7, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:00:42.000000', 'Wrong Answer', NULL, 28),
        (1018, 9, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:00:42.000000', 'Wrong Answer', NULL, 28),
        (1020, 8, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:00:42.000000', 'Wrong Answer', NULL, 28),
        (1002, 8, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:00:48.000000', 'Wrong Answer', NULL, 28),
        (1003, 10, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:00:48.000000', 'Wrong Answer', NULL, 28),
        (1010, 9, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:00:48.000000', 'Wrong Answer', NULL, 28),
        (1017, 8, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:00:48.000000', 'Wrong Answer', NULL, 28),
        (1018, 10, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:00:48.000000', 'Wrong Answer', NULL, 28),
        (3, 8, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:01:00.000000', 'Accepted', NULL, 28),
        (5, 7, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:01:00.000000', 'Accepted', NULL, 28),
        (1004, 8, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:01:00.000000', 'Accepted', NULL, 28),
        (1006, 7, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:01:00.000000', 'Accepted', NULL, 28),
        (1009, 8, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:01:00.000000', 'Accepted', NULL, 28),
        (1011, 7, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:01:00.000000', 'Accepted', NULL, 28),
        (1014, 8, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:01:00.000000', 'Accepted', NULL, 28),
        (1016, 7, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:01:00.000000', 'Accepted', NULL, 28),
        (1019, 8, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:01:00.000000', 'Accepted', NULL, 28),
        (1021, 7, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:01:00.000000', 'Accepted', NULL, 28),
        (5, 8, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:01:06.000000', 'Wrong Answer', NULL, 28),
        (1004, 9, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:01:06.000000', 'Wrong Answer', NULL, 28),
        (1009, 9, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:01:06.000000', 'Wrong Answer', NULL, 28),
        (1011, 8, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:01:06.000000', 'Wrong Answer', NULL, 28),
        (1016, 8, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:01:06.000000', 'Wrong Answer', NULL, 28),
        (1019, 9, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:01:06.000000', 'Wrong Answer', NULL, 28),
        (5, 9, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:01:12.000000', 'Wrong Answer', NULL, 28),
        (1009, 10, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:01:12.000000', 'Wrong Answer', NULL, 28),
        (1016, 9, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:01:12.000000', 'Wrong Answer', NULL, 28),
        (2, 9, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:01:24.000000', 'Accepted', NULL, 28),
        (4, 8, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:01:24.000000', 'Accepted', NULL, 28),
        (1002, 7, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:01:24.000000', 'Accepted', NULL, 28),
        (1003, 9, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:01:24.000000', 'Accepted', NULL, 28),
        (1005, 8, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:01:24.000000', 'Accepted', NULL, 28),
        (1007, 7, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:01:24.000000', 'Accepted', NULL, 28),
        (1008, 9, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:01:24.000000', 'Accepted', NULL, 28),
        (1010, 8, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:01:24.000000', 'Accepted', NULL, 28),
        (1012, 7, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:01:24.000000', 'Accepted', NULL, 28),
        (1013, 9, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:01:24.000000', 'Accepted', NULL, 28),
        (1015, 8, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:01:24.000000', 'Accepted', NULL, 28),
        (1017, 7, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:01:24.000000', 'Accepted', NULL, 28),
        (1018, 9, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:01:24.000000', 'Accepted', NULL, 28),
        (1020, 8, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:01:24.000000', 'Accepted', NULL, 28),
        (1022, 7, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:01:24.000000', 'Accepted', NULL, 28),
        (4, 9, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:01:30.000000', 'Wrong Answer', NULL, 28),
        (1002, 8, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:01:30.000000', 'Wrong Answer', NULL, 28),
        (1003, 10, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:01:30.000000', 'Wrong Answer', NULL, 28),
        (1007, 8, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:01:30.000000', 'Wrong Answer', NULL, 28),
        (1008, 10, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:01:30.000000', 'Wrong Answer', NULL, 28),
        (1010, 9, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:01:30.000000', 'Wrong Answer', NULL, 28),
        (1015, 9, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:01:30.000000', 'Wrong Answer', NULL, 28),
        (1017, 8, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:01:30.000000', 'Wrong Answer', NULL, 28),
        (1018, 10, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:01:30.000000', 'Wrong Answer', NULL, 28),
        (1022, 8, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:01:30.000000', 'Wrong Answer', NULL, 28),
        (4, 10, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:01:36.000000', 'Wrong Answer', NULL, 28),
        (1007, 9, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:01:36.000000', 'Wrong Answer', NULL, 28),
        (1008, 11, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:01:36.000000', 'Wrong Answer', NULL, 28),
        (1015, 10, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:01:36.000000', 'Wrong Answer', NULL, 28),
        (3, 9, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:01:48.000000', 'Accepted', NULL, 28),
        (5, 8, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:01:48.000000', 'Accepted', NULL, 28),
        (1004, 9, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:01:48.000000', 'Accepted', NULL, 28),
        (1006, 8, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:01:48.000000', 'Accepted', NULL, 28),
        (1009, 9, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:01:48.000000', 'Accepted', NULL, 28),
        (1011, 8, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:01:48.000000', 'Accepted', NULL, 28),
        (1014, 9, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:01:48.000000', 'Accepted', NULL, 28),
        (1016, 8, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:01:48.000000', 'Accepted', NULL, 28),
        (1019, 9, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:01:48.000000', 'Accepted', NULL, 28),
        (1021, 8, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:01:48.000000', 'Accepted', NULL, 28),
        (3, 10, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:01:54.000000', 'Wrong Answer', NULL, 28),
        (5, 9, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:01:54.000000', 'Wrong Answer', NULL, 28),
        (1006, 9, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:01:54.000000', 'Wrong Answer', NULL, 28),
        (1009, 10, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:01:54.000000', 'Wrong Answer', NULL, 28),
        (1014, 10, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:01:54.000000', 'Wrong Answer', NULL, 28),
        (1016, 9, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:01:54.000000', 'Wrong Answer', NULL, 28),
        (1021, 9, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:01:54.000000', 'Wrong Answer', NULL, 28),
        (3, 11, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:02:00.000000', 'Wrong Answer', NULL, 28),
        (1006, 10, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:02:00.000000', 'Wrong Answer', NULL, 28),
        (1014, 11, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:02:00.000000', 'Wrong Answer', NULL, 28),
        (2, 10, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:02:12.000000', 'Accepted', NULL, 28),
        (4, 9, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:02:12.000000', 'Accepted', NULL, 28),
        (1002, 8, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:02:12.000000', 'Accepted', NULL, 28),
        (1003, 10, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:02:12.000000', 'Accepted', NULL, 28),
        (1005, 9, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:02:12.000000', 'Accepted', NULL, 28),
        (1007, 8, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:02:12.000000', 'Accepted', NULL, 28),
        (1008, 10, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:02:12.000000', 'Accepted', NULL, 28),
        (1010, 9, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:02:12.000000', 'Accepted', NULL, 28),
        (1012, 8, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:02:12.000000', 'Accepted', NULL, 28),
        (1013, 10, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:02:12.000000', 'Accepted', NULL, 28),
        (1015, 9, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:02:12.000000', 'Accepted', NULL, 28),
        (1017, 8, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:02:12.000000', 'Accepted', NULL, 28),
        (1018, 10, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:02:12.000000', 'Accepted', NULL, 28),
        (1020, 9, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:02:12.000000', 'Accepted', NULL, 28),
        (1022, 8, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:02:12.000000', 'Accepted', NULL, 28),
        (2, 11, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:02:18.000000', 'Wrong Answer', NULL, 28),
        (4, 10, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:02:18.000000', 'Wrong Answer', NULL, 28),
        (1005, 10, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:02:18.000000', 'Wrong Answer', NULL, 28),
        (1007, 9, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:02:18.000000', 'Wrong Answer', NULL, 28),
        (1008, 11, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:02:18.000000', 'Wrong Answer', NULL, 28),
        (1012, 9, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:02:18.000000', 'Wrong Answer', NULL, 28),
        (1013, 11, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:02:18.000000', 'Wrong Answer', NULL, 28),
        (1015, 10, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:02:18.000000', 'Wrong Answer', NULL, 28),
        (2, 12, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:02:24.000000', 'Wrong Answer', NULL, 28),
        (1005, 11, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:02:24.000000', 'Wrong Answer', NULL, 28),
        (1012, 10, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:02:24.000000', 'Wrong Answer', NULL, 28),
        (1013, 12, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:02:24.000000', 'Wrong Answer', NULL, 28),
        (3, 10, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:02:36.000000', 'Accepted', NULL, 28),
        (5, 9, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:02:36.000000', 'Accepted', NULL, 28),
        (1004, 10, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:02:36.000000', 'Accepted', NULL, 28),
        (1006, 9, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:02:36.000000', 'Accepted', NULL, 28),
        (1009, 10, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:02:36.000000', 'Accepted', NULL, 28),
        (1011, 9, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:02:36.000000', 'Accepted', NULL, 28),
        (1014, 10, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:02:36.000000', 'Accepted', NULL, 28),
        (1016, 9, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:02:36.000000', 'Accepted', NULL, 28),
        (1019, 10, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:02:36.000000', 'Accepted', NULL, 28),
        (1021, 9, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:02:36.000000', 'Accepted', NULL, 28),
        (3, 11, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:02:42.000000', 'Wrong Answer', NULL, 28),
        (1004, 11, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:02:42.000000', 'Wrong Answer', NULL, 28),
        (1006, 10, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:02:42.000000', 'Wrong Answer', NULL, 28),
        (1011, 10, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:02:42.000000', 'Wrong Answer', NULL, 28),
        (1014, 11, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:02:42.000000', 'Wrong Answer', NULL, 28),
        (1004, 12, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:02:48.000000', 'Wrong Answer', NULL, 28),
        (1011, 11, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:02:48.000000', 'Wrong Answer', NULL, 28),
        (2, 11, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:03:00.000000', 'Accepted', NULL, 28),
        (4, 10, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:03:00.000000', 'Accepted', NULL, 28),
        (1002, 9, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:03:00.000000', 'Accepted', NULL, 28),
        (1003, 11, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:03:00.000000', 'Accepted', NULL, 28),
        (1005, 10, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:03:00.000000', 'Accepted', NULL, 28),
        (1007, 9, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:03:00.000000', 'Accepted', NULL, 28),
        (1008, 11, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:03:00.000000', 'Accepted', NULL, 28),
        (1010, 10, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:03:00.000000', 'Accepted', NULL, 28),
        (1012, 9, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:03:00.000000', 'Accepted', NULL, 28),
        (1013, 11, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:03:00.000000', 'Accepted', NULL, 28),
        (1015, 10, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:03:00.000000', 'Accepted', NULL, 28),
        (1017, 9, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:03:00.000000', 'Accepted', NULL, 28),
        (2, 12, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:03:06.000000', 'Wrong Answer', NULL, 28),
        (1002, 10, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:03:06.000000', 'Wrong Answer', NULL, 28),
        (1003, 12, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:03:06.000000', 'Wrong Answer', NULL, 28),
        (1005, 11, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:03:06.000000', 'Wrong Answer', NULL, 28),
        (1010, 11, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:03:06.000000', 'Wrong Answer', NULL, 28),
        (1012, 10, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:03:06.000000', 'Wrong Answer', NULL, 28),
        (1013, 12, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:03:06.000000', 'Wrong Answer', NULL, 28),
        (1017, 10, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:03:06.000000', 'Wrong Answer', NULL, 28),
        (1002, 11, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:03:12.000000', 'Wrong Answer', NULL, 28),
        (1003, 13, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:03:12.000000', 'Wrong Answer', NULL, 28),
        (1010, 12, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:03:12.000000', 'Wrong Answer', NULL, 28),
        (1017, 11, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:03:12.000000', 'Wrong Answer', NULL, 28),
        (3, 11, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:03:24.000000', 'Accepted', NULL, 28),
        (5, 10, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:03:24.000000', 'Accepted', NULL, 28),
        (1004, 11, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:03:24.000000', 'Accepted', NULL, 28),
        (1006, 10, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:03:24.000000', 'Accepted', NULL, 28),
        (1009, 11, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:03:24.000000', 'Accepted', NULL, 28),
        (1011, 10, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:03:24.000000', 'Accepted', NULL, 28),
        (1014, 11, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:03:24.000000', 'Accepted', NULL, 28),
        (1016, 10, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:03:24.000000', 'Accepted', NULL, 28),
        (5, 11, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:03:30.000000', 'Wrong Answer', NULL, 28),
        (1004, 12, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:03:30.000000', 'Wrong Answer', NULL, 28),
        (1009, 12, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:03:30.000000', 'Wrong Answer', NULL, 28),
        (1011, 11, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:03:30.000000', 'Wrong Answer', NULL, 28),
        (1016, 11, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:03:30.000000', 'Wrong Answer', NULL, 28),
        (5, 12, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:03:36.000000', 'Wrong Answer', NULL, 28),
        (1009, 13, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:03:36.000000', 'Wrong Answer', NULL, 28),
        (2, 12, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:03:48.000000', 'Accepted', NULL, 28),
        (4, 11, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:03:48.000000', 'Accepted', NULL, 28),
        (1002, 10, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:03:48.000000', 'Accepted', NULL, 28),
        (1003, 12, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:03:48.000000', 'Accepted', NULL, 28),
        (1005, 11, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:03:48.000000', 'Accepted', NULL, 28),
        (1007, 10, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:03:48.000000', 'Accepted', NULL, 28),
        (1008, 12, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:03:48.000000', 'Accepted', NULL, 28),
        (1010, 11, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:03:48.000000', 'Accepted', NULL, 28),
        (1012, 10, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:03:48.000000', 'Accepted', NULL, 28),
        (1013, 12, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:03:48.000000', 'Accepted', NULL, 28),
        (1015, 11, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:03:48.000000', 'Accepted', NULL, 28),
        (1017, 10, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:03:48.000000', 'Accepted', NULL, 28),
        (4, 12, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:03:54.000000', 'Wrong Answer', NULL, 28),
        (1002, 11, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:03:54.000000', 'Wrong Answer', NULL, 28),
        (1003, 13, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:03:54.000000', 'Wrong Answer', NULL, 28),
        (1007, 11, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:03:54.000000', 'Wrong Answer', NULL, 28),
        (1008, 13, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:03:54.000000', 'Wrong Answer', NULL, 28),
        (1010, 12, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:03:54.000000', 'Wrong Answer', NULL, 28),
        (1015, 12, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:03:54.000000', 'Wrong Answer', NULL, 28),
        (1017, 11, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:03:54.000000', 'Wrong Answer', NULL, 28),
        (4, 13, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:04:00.000000', 'Wrong Answer', NULL, 28),
        (1007, 12, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:04:00.000000', 'Wrong Answer', NULL, 28),
        (1008, 14, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:04:00.000000', 'Wrong Answer', NULL, 28),
        (3, 12, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:04:12.000000', 'Accepted', NULL, 28),
        (5, 11, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:04:12.000000', 'Accepted', NULL, 28),
        (1004, 12, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:04:12.000000', 'Accepted', NULL, 28),
        (1006, 11, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:04:12.000000', 'Accepted', NULL, 28),
        (1009, 12, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:04:12.000000', 'Accepted', NULL, 28),
        (1011, 11, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:04:12.000000', 'Accepted', NULL, 28),
        (1014, 12, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:04:12.000000', 'Accepted', NULL, 28),
        (1016, 11, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:04:12.000000', 'Accepted', NULL, 28),
        (3, 13, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:04:18.000000', 'Wrong Answer', NULL, 28),
        (5, 12, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:04:18.000000', 'Wrong Answer', NULL, 28),
        (1006, 12, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:04:18.000000', 'Wrong Answer', NULL, 28),
        (1009, 13, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:04:18.000000', 'Wrong Answer', NULL, 28),
        (3, 14, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:04:24.000000', 'Wrong Answer', NULL, 28),
        (1006, 13, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:04:24.000000', 'Wrong Answer', NULL, 28),
        (2, 13, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:04:36.000000', 'Accepted', NULL, 28),
        (4, 12, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:04:36.000000', 'Accepted', NULL, 28),
        (1002, 11, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:04:36.000000', 'Accepted', NULL, 28),
        (1003, 13, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:04:36.000000', 'Accepted', NULL, 28),
        (1005, 12, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:04:36.000000', 'Accepted', NULL, 28),
        (1007, 11, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:04:36.000000', 'Accepted', NULL, 28),
        (1008, 13, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:04:36.000000', 'Accepted', NULL, 28),
        (1010, 12, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:04:36.000000', 'Accepted', NULL, 28),
        (1012, 11, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:04:36.000000', 'Accepted', NULL, 28),
        (1013, 13, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:04:36.000000', 'Accepted', NULL, 28),
        (1015, 12, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:04:36.000000', 'Accepted', NULL, 28),
        (1017, 11, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:04:36.000000', 'Accepted', NULL, 28),
        (2, 14, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:04:42.000000', 'Wrong Answer', NULL, 28),
        (4, 13, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:04:42.000000', 'Wrong Answer', NULL, 28),
        (1005, 13, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:04:42.000000', 'Wrong Answer', NULL, 28),
        (1007, 12, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:04:42.000000', 'Wrong Answer', NULL, 28),
        (1008, 14, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:04:42.000000', 'Wrong Answer', NULL, 28),
        (1012, 12, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:04:42.000000', 'Wrong Answer', NULL, 28),
        (2, 15, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:04:48.000000', 'Wrong Answer', NULL, 28),
        (1005, 14, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:04:48.000000', 'Wrong Answer', NULL, 28),
        (1012, 13, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:04:48.000000', 'Wrong Answer', NULL, 28),
        (3, 13, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:05:00.000000', 'Accepted', NULL, 28),
        (5, 12, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:05:00.000000', 'Accepted', NULL, 28),
        (1004, 13, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:05:00.000000', 'Accepted', NULL, 28),
        (1006, 12, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:05:00.000000', 'Accepted', NULL, 28),
        (1009, 13, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:05:00.000000', 'Accepted', NULL, 28),
        (1011, 12, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:05:00.000000', 'Accepted', NULL, 28),
        (3, 14, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:05:06.000000', 'Wrong Answer', NULL, 28),
        (1004, 14, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:05:06.000000', 'Wrong Answer', NULL, 28),
        (1006, 13, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:05:06.000000', 'Wrong Answer', NULL, 28),
        (1011, 13, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:05:06.000000', 'Wrong Answer', NULL, 28),
        (1004, 15, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:05:12.000000', 'Wrong Answer', NULL, 28),
        (1011, 14, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:05:12.000000', 'Wrong Answer', NULL, 28),
        (2, 14, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:05:24.000000', 'Accepted', NULL, 28),
        (4, 13, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:05:24.000000', 'Accepted', NULL, 28),
        (1002, 12, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:05:24.000000', 'Accepted', NULL, 28),
        (1003, 14, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:05:24.000000', 'Accepted', NULL, 28),
        (1005, 13, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:05:24.000000', 'Accepted', NULL, 28),
        (1007, 12, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:05:24.000000', 'Accepted', NULL, 28),
        (1008, 14, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:05:24.000000', 'Accepted', NULL, 28),
        (1010, 13, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:05:24.000000', 'Accepted', NULL, 28),
        (1012, 12, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:05:24.000000', 'Accepted', NULL, 28),
        (2, 15, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:05:30.000000', 'Wrong Answer', NULL, 28),
        (1002, 13, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:05:30.000000', 'Wrong Answer', NULL, 28),
        (1003, 15, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:05:30.000000', 'Wrong Answer', NULL, 28),
        (1005, 14, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:05:30.000000', 'Wrong Answer', NULL, 28),
        (1010, 14, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:05:30.000000', 'Wrong Answer', NULL, 28),
        (1012, 13, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:05:30.000000', 'Wrong Answer', NULL, 28),
        (1002, 14, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:05:36.000000', 'Wrong Answer', NULL, 28),
        (1003, 16, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:05:36.000000', 'Wrong Answer', NULL, 28),
        (3, 14, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:05:48.000000', 'Accepted', NULL, 28),
        (5, 13, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:05:48.000000', 'Accepted', NULL, 28),
        (1004, 14, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:05:48.000000', 'Accepted', NULL, 28),
        (1006, 13, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:05:48.000000', 'Accepted', NULL, 28),
        (1009, 14, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:05:48.000000', 'Accepted', NULL, 28),
        (1011, 13, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:05:48.000000', 'Accepted', NULL, 28),
        (5, 14, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:05:54.000000', 'Wrong Answer', NULL, 28),
        (1004, 15, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:05:54.000000', 'Wrong Answer', NULL, 28),
        (1009, 15, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:05:54.000000', 'Wrong Answer', NULL, 28),
        (1011, 14, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:05:54.000000', 'Wrong Answer', NULL, 28),
        (5, 15, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:06:00.000000', 'Wrong Answer', NULL, 28),
        (2, 15, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:06:12.000000', 'Accepted', NULL, 28),
        (4, 14, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:06:12.000000', 'Accepted', NULL, 28),
        (1002, 13, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:06:12.000000', 'Accepted', NULL, 28),
        (1003, 15, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:06:12.000000', 'Accepted', NULL, 28),
        (1005, 14, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:06:12.000000', 'Accepted', NULL, 28),
        (1007, 13, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:06:12.000000', 'Accepted', NULL, 28),
        (1008, 15, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:06:12.000000', 'Accepted', NULL, 28),
        (1010, 14, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:06:12.000000', 'Accepted', NULL, 28),
        (1012, 13, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:06:12.000000', 'Accepted', NULL, 28),
        (4, 15, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:06:18.000000', 'Wrong Answer', NULL, 28),
        (1002, 14, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:06:18.000000', 'Wrong Answer', NULL, 28),
        (1003, 16, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:06:18.000000', 'Wrong Answer', NULL, 28),
        (1007, 14, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:06:18.000000', 'Wrong Answer', NULL, 28),
        (4, 16, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:06:24.000000', 'Wrong Answer', NULL, 28),
        (1007, 15, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:06:24.000000', 'Wrong Answer', NULL, 28),
        (3, 15, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:06:36.000000', 'Accepted', NULL, 28),
        (5, 14, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:06:36.000000', 'Accepted', NULL, 28),
        (1004, 15, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:06:36.000000', 'Accepted', NULL, 28),
        (1006, 14, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:06:36.000000', 'Accepted', NULL, 28),
        (1009, 15, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:06:36.000000', 'Accepted', NULL, 28),
        (1011, 14, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:06:36.000000', 'Accepted', NULL, 28),
        (3, 16, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:06:42.000000', 'Wrong Answer', NULL, 28),
        (5, 15, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:06:42.000000', 'Wrong Answer', NULL, 28),
        (1006, 15, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:06:42.000000', 'Wrong Answer', NULL, 28),
        (3, 17, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:06:48.000000', 'Wrong Answer', NULL, 28),
        (1006, 16, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:06:48.000000', 'Wrong Answer', NULL, 28),
        (2, 16, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:07:00.000000', 'Accepted', NULL, 28),
        (4, 15, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:07:00.000000', 'Accepted', NULL, 28),
        (1002, 14, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:07:00.000000', 'Accepted', NULL, 28),
        (1003, 16, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:07:00.000000', 'Accepted', NULL, 28),
        (1005, 15, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:07:00.000000', 'Accepted', NULL, 28),
        (1007, 14, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:07:00.000000', 'Accepted', NULL, 28),
        (2, 17, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:07:06.000000', 'Wrong Answer', NULL, 28),
        (4, 16, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:07:06.000000', 'Wrong Answer', NULL, 28),
        (1005, 16, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:07:06.000000', 'Wrong Answer', NULL, 28),
        (1007, 15, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:07:06.000000', 'Wrong Answer', NULL, 28),
        (2, 18, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:07:12.000000', 'Wrong Answer', NULL, 28),
        (1005, 17, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:07:12.000000', 'Wrong Answer', NULL, 28),
        (3, 16, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:07:24.000000', 'Accepted', NULL, 28),
        (5, 15, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:07:24.000000', 'Accepted', NULL, 28),
        (1004, 16, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:07:24.000000', 'Accepted', NULL, 28),
        (1006, 15, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:07:24.000000', 'Accepted', NULL, 28),
        (3, 17, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:07:30.000000', 'Wrong Answer', NULL, 28),
        (1004, 17, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:07:30.000000', 'Wrong Answer', NULL, 28),
        (1006, 16, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:07:30.000000', 'Wrong Answer', NULL, 28),
        (2, 17, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:07:48.000000', 'Accepted', NULL, 28),
        (4, 16, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:07:48.000000', 'Accepted', NULL, 28),
        (1002, 15, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:07:48.000000', 'Accepted', NULL, 28),
        (1003, 17, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:07:48.000000', 'Accepted', NULL, 28),
        (1005, 16, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:07:48.000000', 'Accepted', NULL, 28),
        (1007, 15, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:07:48.000000', 'Accepted', NULL, 28),
        (2, 18, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:07:54.000000', 'Wrong Answer', NULL, 28),
        (1002, 16, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:07:54.000000', 'Wrong Answer', NULL, 28),
        (1003, 18, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:07:54.000000', 'Wrong Answer', NULL, 28),
        (1005, 17, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:07:54.000000', 'Wrong Answer', NULL, 28),
        (1002, 17, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:08:00.000000', 'Wrong Answer', NULL, 28),
        (3, 17, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:08:12.000000', 'Accepted', NULL, 28),
        (5, 16, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:08:12.000000', 'Accepted', NULL, 28),
        (1004, 17, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:08:12.000000', 'Accepted', NULL, 28),
        (1006, 16, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:08:12.000000', 'Accepted', NULL, 28),
        (5, 17, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:08:18.000000', 'Wrong Answer', NULL, 28),
        (5, 18, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:08:24.000000', 'Wrong Answer', NULL, 28),
        (2, 18, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:08:36.000000', 'Accepted', NULL, 28),
        (4, 17, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:08:36.000000', 'Accepted', NULL, 28),
        (1002, 16, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:08:36.000000', 'Accepted', NULL, 28),
        (1003, 18, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:08:36.000000', 'Accepted', NULL, 28),
        (1005, 17, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:08:36.000000', 'Accepted', NULL, 28),
        (1007, 16, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:08:36.000000', 'Accepted', NULL, 28),
        (4, 18, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:08:42.000000', 'Wrong Answer', NULL, 28),
        (1002, 17, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:08:42.000000', 'Wrong Answer', NULL, 28),
        (4, 19, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:08:48.000000', 'Wrong Answer', NULL, 28),
        (3, 18, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:09:00.000000', 'Accepted', NULL, 28),
        (5, 17, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:09:00.000000', 'Accepted', NULL, 28),
        (3, 19, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:09:06.000000', 'Wrong Answer', NULL, 28),
        (5, 18, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:09:06.000000', 'Wrong Answer', NULL, 28),
        (3, 20, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:09:12.000000', 'Wrong Answer', NULL, 28),
        (2, 19, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:09:24.000000', 'Accepted', NULL, 28),
        (4, 18, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:09:24.000000', 'Accepted', NULL, 28),
        (1002, 17, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:09:24.000000', 'Accepted', NULL, 28),
        (2, 20, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:09:30.000000', 'Wrong Answer', NULL, 28),
        (4, 19, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:09:30.000000', 'Wrong Answer', NULL, 28),
        (3, 19, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:09:48.000000', 'Accepted', NULL, 28),
        (5, 18, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:09:48.000000', 'Accepted', NULL, 28),
        (3, 20, '#include <iostream>
using namespace std;
int main() {
    cout << 0;
    return 0;
}
', 'cpp', '2026-12-30 13:09:54.000000', 'Wrong Answer', NULL, 28),
        (2, 20, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:10:12.000000', 'Accepted', NULL, 28),
        (4, 19, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:10:12.000000', 'Accepted', NULL, 28),
        (1002, 18, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:10:12.000000', 'Accepted', NULL, 28),
        (3, 20, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:10:36.000000', 'Accepted', NULL, 28),
        (5, 19, '#include <iostream>
using namespace std;
int main() {
    // accepted solution
    return 0;
}', 'cpp', '2026-12-30 13:10:36.000000', 'Accepted', NULL, 28);
