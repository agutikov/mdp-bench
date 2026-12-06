// The common part of the microbenchmarks (tools/microbench/harness.h): what it reads as a trace, and above all that a
// candidate whose answer differs from the reference's is told and gets no number. Counts and text only, no time.
#include "check.h"

#include "harness.h"

#include <cstdio>
#include <filesystem>
#include <fstream>
#include <string>
#include <unistd.h>
#include <vector>

namespace {

using microbench::candidate;
using microbench::digest;
using microbench::record;
using microbench::trace;

std::string directory;

std::string write(const char* name, const std::string& text)
{
    const std::string path = directory + "/" + name;
    std::ofstream(path) << text;
    return path;
}

const char* const small = "# microbench-trace 1\n"
                          "# sweep some value 7 role req\n"
                          "# block_size 1000\n"
                          "s 1 5 2500 0\n"
                          "s 1 5 2500 2\n"
                          "\n"
                          "r 2 9 64 0\n"
                          "c 1 5 64\n";

uint64_t sum(const trace& t, digest& d)
{
    for (const record& r : t.records) {
        d.add(r.id);
    }
    return t.records.size();
}
uint64_t sum_again(const trace& t, digest& d)
{
    return sum(t, d);
}
uint64_t one_short(const trace& t, digest& d)
{
    for (size_t i = 0; i + 1 < t.records.size(); i++) {
        d.add(t.records[i].id);
    }
    return t.records.size();
}
uint64_t nothing(const trace& /*t*/, digest& /*d*/)
{
    return 0;
}

struct result
{
    int status = 0;
    std::string out;
};

result call(std::span<const candidate> candidates, const std::vector<std::string>& args)
{
    std::vector<const char*> argv = { "area" };
    for (const std::string& a : args) {
        argv.push_back(a.c_str());
    }
    std::FILE* out = std::tmpfile();
    result r;
    r.status = microbench::run(static_cast<int>(argv.size()), argv.data(), "area", candidates, out);
    std::rewind(out);
    for (int c = std::fgetc(out); c != EOF; c = std::fgetc(out)) {
        r.out += static_cast<char>(c);
    }
    std::fclose(out);
    return r;
}

bool holds(const std::string& text, const char* what)
{
    return text.find(what) != std::string::npos;
}

void reading()
{
    std::string error;
    const auto t = microbench::read_trace(write("small.trace", small), error);
    CHECK(t.has_value());
    if (!t) {
        std::fprintf(stderr, "%s\n", error.c_str());
        return;
    }
    CHECK_EQ(t->records.size(), 4u);
    CHECK(t->sweep == "some" && t->value == "7" && t->role == "req");
    CHECK_EQ(t->block_size, 1000u);
    CHECK_EQ(t->peers, 2u);
    CHECK_EQ(t->blocks(2500), 3u);
    CHECK_EQ(t->payload(2500, 0), 1000u);
    CHECK_EQ(t->payload(2500, 2), 500u);
    CHECK_EQ(t->blocks(1000), 1u);
    CHECK_EQ(t->payload(64, 0), 64u);
    CHECK_EQ(t->records[3].kind, 'c');
    CHECK_EQ(t->records[3].entry, 64);
    const char* const bad[] = { "s 1 5 10 0\n",
                                "# microbench-trace 1\ns 1 5 10\n",
                                "# microbench-trace 1\ns 0 5 10 0\n",
                                "# microbench-trace 1\nx 1 5 10 0\n",
                                "# microbench-trace 1\nc 1 5 64 3\n",
                                "# microbench-trace 1\n# block_size 1000\ns 1 5 2500 3\n" };
    for (const char* text : bad) {
        CHECK(!microbench::read_trace(write("bad.trace", text), error).has_value());
        CHECK(holds(error, "bad.trace"));
    }
    CHECK(!microbench::read_trace(directory + "/none.trace", error).has_value());
}

void answers()
{
    const std::string input = write("small.trace", small);
    const candidate right[] = { { "first", "adds the ids", sum }, { "second", "the same", sum_again } };
    const candidate wrong[] = { { "first", "adds the ids", sum },
                                { "second", "the same", sum_again },
                                { "short", "forgets the last", one_short } };

    result r = call(right, { "--list" });
    CHECK_EQ(r.status, 0);
    CHECK(holds(r.out, "(reference) adds the ids"));
    r = call(right, { "--check", "--inputs", directory + "/one" });
    CHECK_EQ(r.status, 2); // no trace there
    std::filesystem::create_directory(directory + "/one");
    std::filesystem::copy_file(input, directory + "/one/small.trace");
    r = call(right, { "--check", "--inputs", directory + "/one" });
    CHECK_EQ(r.status, 0);
    CHECK(!holds(r.out, "DIFFERS"));
    r = call(wrong, { "--check", "--inputs", directory + "/one" });
    CHECK_EQ(r.status, 1);
    CHECK(holds(r.out, "short") && holds(r.out, "DIFFERS"));

    const std::string json = directory + "/out.json";
    r = call(wrong, { "--candidate", "second", "--input", input, "--repeat", "3", "--json", json });
    CHECK_EQ(r.status, 0);
    CHECK(holds(r.out, R"("schema": "microbench/1")") && holds(r.out, R"("answer_matches": true)") &&
          holds(r.out, R"("operations": 4,)"));
    std::ifstream f(json);
    std::string line;
    CHECK(static_cast<bool>(std::getline(f, line)));
    CHECK(line + "\n" == r.out);
    r = call(wrong, { "--candidate", "short", "--input", input });
    CHECK_EQ(r.status, 1);
    CHECK(r.out.empty()); // no number for a wrong answer

    CHECK_EQ(call(right, { "--candidate", "third", "--input", input }).status, 2);
    CHECK_EQ(call(right, { "--candidate", "second", "--input", input, "--repeat", "0" }).status, 2);
    CHECK_EQ(call(right, { "--list", "--check" }).status, 2);
    CHECK_EQ(call(right, {}).status, 2);
    const candidate idle[] = { { "idle", "has nothing to do", nothing } };
    CHECK_EQ(call(idle, { "--check", "--inputs", directory + "/one" }).status, 2);
}

} // namespace

int main()
{
    char name[] = "/tmp/microbench-test-XXXXXX";
    if (mkdtemp(name) == nullptr) {
        return 1;
    }
    directory = name;
    reading();
    answers();
    std::filesystem::remove_all(directory);
    return CHECK_RESULT();
}
