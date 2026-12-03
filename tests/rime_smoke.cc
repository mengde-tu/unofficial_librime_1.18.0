#include <rime_api.h>

#include <chrono>
#include <cstdio>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>

int main(int argc, char** argv) {
  if (argc != 4) return 2;
  auto* api = rime_get_api();
  RIME_STRUCT(RimeTraits, traits);
  traits.shared_data_dir = "/usr/share/rime-data";
  traits.user_data_dir = argv[1];
  traits.distribution_name = "Local Rime upgrade test";
  traits.distribution_code_name = "rime-upgrade-test";
  traits.distribution_version = "1";
  traits.app_name = "rime.upgrade-test";
  traits.min_log_level = 0;
  traits.log_dir = argv[2];
  api->setup(&traits);
  api->initialize(&traits);
  std::fprintf(stderr, "librime=%s\n", api->get_version());
  if (api->start_maintenance(False)) api->join_maintenance_thread();
  auto session = api->create_session();
  if (!session || !api->select_schema(session, "rime_ice")) return 3;
  api->set_option(session, "ascii_mode", False);
  api->set_option(session, "emoji", False);

  std::ifstream cases(argv[3]);
  std::puts("id\tinput\tgold\ttop\tgold_rank\tms\tcandidates");
  std::string line;
  while (std::getline(cases, line)) {
    if (line.empty() || line[0] == '#') continue;
    std::vector<std::string> fields;
    std::stringstream stream(line);
    std::string field;
    while (std::getline(stream, field, '\t')) fields.push_back(field);
    if (fields.size() < 3 || fields[0] == "id") continue;
    api->clear_composition(session);
    const auto start = std::chrono::steady_clock::now();
    api->simulate_key_sequence(session, fields[1].c_str());
    RimeCandidateListIterator iter = {};
    std::vector<std::string> candidates;
    if (api->candidate_list_begin(session, &iter)) {
      while (candidates.size() < 32 && api->candidate_list_next(&iter))
        candidates.emplace_back(iter.candidate.text ? iter.candidate.text : "");
      api->candidate_list_end(&iter);
    }
    const double ms = std::chrono::duration<double, std::milli>(
        std::chrono::steady_clock::now() - start).count();
    if (candidates.empty()) {
      std::fprintf(stderr, "No candidates for %s\n", fields[1].c_str());
      return 4;
    }
    int rank = -1;
    std::string shown;
    for (size_t i = 0; i < candidates.size(); ++i) {
      if (candidates[i] == fields[2]) rank = static_cast<int>(i);
      if (i < 10) shown += (i ? "|" : "") + candidates[i];
    }
    std::printf("%s\t%s\t%s\t%s\t%d\t%.3f\t%s\n", fields[0].c_str(),
                fields[1].c_str(), fields[2].c_str(), candidates[0].c_str(), rank,
                ms, shown.c_str());
  }

  api->clear_composition(session);
  api->simulate_key_sequence(session, "nihaoshijie");
  if (!api->commit_composition(session)) return 5;
  RIME_STRUCT(RimeCommit, commit);
  if (!api->get_commit(session, &commit) || !commit.text || !*commit.text) return 6;
  std::fprintf(stderr, "commit=%s\n", commit.text);
  api->free_commit(&commit);
  api->destroy_session(session);
  api->finalize();
  return 0;
}
