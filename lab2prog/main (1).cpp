#include <algorithm>
#include <fstream>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>
#ifdef _WIN32
#include <windows.h>
#endif

using namespace std;

namespace {
bool is_letter(char32_t c) {
    return (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') ||
           (c >= 0x410 && c <= 0x44F) || c == 0x401 || c == 0x451;
}

void shift_first_letter(string& s) {
    if (s.empty()) return;
    const unsigned char b0 = static_cast<unsigned char>(s[0]);
    size_t len;
    char32_t cp;
    if (b0 < 0x80) {
        len = 1;
        cp = b0;
    } else if ((b0 >> 5) == 0x6 && s.size() >= 2) {
        len = 2;
        cp = (static_cast<char32_t>(b0 & 0x1F) << 6) |
             static_cast<char32_t>(static_cast<unsigned char>(s[1]) & 0x3F);
    } else {
        return;
    }
    if (!is_letter(cp)) return;

    ++cp;
    string enc;
    if (cp < 0x80) {
        enc += static_cast<char>(cp);
    } else {
        enc += static_cast<char>(0xC0 | (cp >> 6));
        enc += static_cast<char>(0x80 | (cp & 0x3F));
    }
    s.replace(0, len, enc);
}
}

class JaggedArray {
    vector<vector<string>> data_;

    static vector<string> split(const string& line, char delim) {
        vector<string> out;
        string cur;
        stringstream ss(line);
        while (getline(ss, cur, delim)) out.push_back(cur);
        return out;
    }

    static vector<vector<string>> parse_json(const string& text) {
        vector<vector<string>> res;
        int depth = 0;
        bool in_str = false;
        string cur;
        for (size_t p = 0; p < text.size(); ++p) {
            char c = text[p];
            if (in_str) {
                if (c == '\\' && p + 1 < text.size()) {
                    char n = text[++p];
                    switch (n) {
                        case 'n': cur += '\n'; break;
                        case 't': cur += '\t'; break;
                        default:  cur += n;
                    }
                } else if (c == '"') {
                    in_str = false;
                    res.back().push_back(cur);
                    cur.clear();
                } else {
                    cur += c;
                }
            } else if (c == '"') {
                if (depth != 2) throw runtime_error("JSON: ожидался массив массивов строк");
                in_str = true;
            } else if (c == '[') {
                if (++depth == 2) res.emplace_back();
            } else if (c == ']') {
                --depth;
            }
        }
        return res;
    }

public:
    JaggedArray() = default;
    explicit JaggedArray(vector<vector<string>> d) : data_(std::move(d)) {}

    static JaggedArray from_file(const string& path) {
        ifstream in(path, ios::binary);
        if (!in) throw runtime_error("Не удалось открыть файл: " + path);

        string ext = path.substr(path.find_last_of('.') == string::npos ? path.size()
                                                                        : path.find_last_of('.') + 1);
        transform(ext.begin(), ext.end(), ext.begin(), ::tolower);

        if (ext == "json") {
            stringstream buf;
            buf << in.rdbuf();
            return JaggedArray(parse_json(buf.str()));
        }

        vector<vector<string>> rows;
        string line;
        while (getline(in, line)) {
            if (!line.empty() && line.back() == '\r') line.pop_back();
            if (ext == "csv") {
                rows.push_back(split(line, ','));
            } else {
                istringstream ss(line);
                vector<string> row;
                string w;
                while (ss >> w) row.push_back(w);
                rows.push_back(std::move(row));
            }
        }
        return JaggedArray(std::move(rows));
    }

    vector<string>& operator[](size_t i) { return data_.at(i); }
    const vector<string>& operator[](size_t i) const { return data_.at(i); }
    size_t rows() const { return data_.size(); }

    void erase_at(size_t i, size_t j) {
        auto& row = data_.at(i);
        if (j >= row.size()) throw out_of_range("erase_at: индекс столбца вне диапазона");
        row.erase(row.begin() + static_cast<ptrdiff_t>(j));
    }

    size_t erase_value(const string& item) {
        size_t removed = 0;
        for (auto& row : data_) {
            auto it = remove(row.begin(), row.end(), item);
            removed += static_cast<size_t>(row.end() - it);
            row.erase(it, row.end());
        }
        return removed;
    }

    void add_endline(size_t k, const string& item) { data_.at(k).push_back(item); }

    void sort_rows() {
        for (auto& row : data_) sort(row.begin(), row.end());
    }

    JaggedArray operator+(const JaggedArray& rhs) const {
        JaggedArray res;
        const size_t rowsCount = min(data_.size(), rhs.data_.size());
        res.data_.resize(rowsCount);
        for (size_t i = 0; i < rowsCount; ++i) {
            const size_t colsCount = min(data_[i].size(), rhs.data_[i].size());
            for (size_t j = 0; j < colsCount; ++j)
                res.data_[i].push_back(data_[i][j] + rhs.data_[i][j]);
        }
        return res;
    }

    JaggedArray& operator++() {
        for (auto& row : data_)
            for (auto& s : row) shift_first_letter(s);
        return *this;
    }
    JaggedArray operator++(int) {
        JaggedArray old = *this;
        ++(*this);
        return old;
    }

    void print(ostream& os = cout) const {
        static const char* colors[] = {"\033[31m", "\033[32m", "\033[33m",
                                       "\033[34m", "\033[35m", "\033[36m"};
        for (size_t i = 0; i < data_.size(); ++i) {
            os << colors[i % 6] << "[" << i << "] ";
            for (size_t j = 0; j < data_[i].size(); ++j)
                os << data_[i][j] << (j + 1 < data_[i].size() ? " | " : "");
            os << "\033[0m\n";
        }
    }
};

int main(int argc, char* argv[]) {
#ifdef _WIN32
    SetConsoleOutputCP(CP_UTF8);
    HANDLE h = GetStdHandle(STD_OUTPUT_HANDLE);
    DWORD mode = 0;
    if (GetConsoleMode(h, &mode)) SetConsoleMode(h, mode | 0x0004);
#endif
    try {
        string path = argc > 1 ? argv[1] : "data.csv";
        JaggedArray A = JaggedArray::from_file(path);

        cout << "Исходный массив A:\n";
        A.print();
        cout << "\nA[0][1] = " << A[0][1] << "\n";

        JaggedArray B({{"1", "2"},
                       {"y", "w", "q"},
                       {"!", "?", "extra"},
                       {"лишняя строка"}});
        cout << "\nМассив B:\n";
        B.print();
        cout << "\nA + B:\n";
        (A + B).print();

        JaggedArray C = A;
        cout << "\n++C:\n";
        ++C;
        C.print();
        cout << "\nD = C++ (D - значение до увеличения, C - после):\n";
        JaggedArray D = C++;
        cout << "D:\n";
        D.print();
        cout << "C:\n";
        C.print();

        cout << "\nadd_endline(0, \"new\"):\n";
        A.add_endline(0, "new");
        A.print();

        cout << "\nerase_at(2, 0):\n";
        A.erase_at(2, 0);
        A.print();

        cout << "\nerase_value(\"cd\"): удалено " << A.erase_value("cd") << "\n";
        A.print();

        cout << "\nСортировка внутри строк:\n";
        A.sort_rows();
        A.print();
    } catch (const exception& e) {
        cerr << "Ошибка: " << e.what() << "\n";
        return 1;
    }
    return 0;
}
