/**
 * entity_resolver.cpp
 * Links the same rugby match across three different API sources.
 *
 * Problem: Each API uses its own internal match ID.
 * Solution: Join on composite key = (ISO_date, team_a_canonical, team_b_canonical)
 *
 * Fuzzy matching via Levenshtein distance handles team name variations.
 */
#include <string>
#include <vector>
#include <unordered_map>
#include <algorithm>
#include <cctype>

// ── Canonical team name lookup ────────────────────────────────────────────────
static const std::unordered_map<std::string, std::string> TEAM_CANONICAL = {
    {"All Blacks",      "new_zealand"},  {"NZL",         "new_zealand"},
    {"New Zealand",     "new_zealand"},  {"Springboks",  "south_africa"},
    {"South Africa",    "south_africa"}, {"RSA",         "south_africa"},
    {"Wallabies",       "australia"},    {"AUS",         "australia"},
    {"Australia",       "australia"},    {"Pumas",       "argentina"},
    {"Argentina",       "argentina"},    {"ARG",         "argentina"},
    {"Flying Fijians",  "fiji"},         {"Fiji",        "fiji"},
    {"FIJ",             "fiji"},         {"Ireland",     "ireland"},
    {"IRL",             "ireland"},      {"England",     "england"},
    {"ENG",             "england"},      {"Scotland",    "scotland"},
    {"SCO",             "scotland"},     {"Wales",       "wales"},
    {"WAL",             "wales"},        {"France",      "france"},
    {"FRA",             "france"},       {"Les Bleus",   "france"},
    {"Italy",           "italy"},        {"ITA",         "italy"},
};

// ── Levenshtein distance ──────────────────────────────────────────────────────
int levenshtein(const std::string& a, const std::string& b) {
    // TODO: implement Wagner-Fischer dynamic programming algorithm
    // Returns edit distance between strings a and b
    return static_cast<int>(std::abs((int)a.size() - (int)b.size()));
}

// ── Name normalization ────────────────────────────────────────────────────────
std::string normalize_team_name(const std::string& raw_name) {
    // Exact lookup first
    auto it = TEAM_CANONICAL.find(raw_name);
    if (it != TEAM_CANONICAL.end()) return it->second;

    // Fuzzy match: find canonical with min Levenshtein distance
    std::string best_match;
    int best_dist = INT_MAX;
    for (const auto& [key, canonical] : TEAM_CANONICAL) {
        int dist = levenshtein(raw_name, key);
        if (dist < best_dist) {
            best_dist  = dist;
            best_match = canonical;
        }
    }
    // TODO: log fuzzy matches for manual review
    return (best_dist <= 2) ? best_match : raw_name;
}

// ── Composite key builder ─────────────────────────────────────────────────────
std::string build_composite_key(const std::string& date,
                                 const std::string& team_a_raw,
                                 const std::string& team_b_raw) {
    std::string a = normalize_team_name(team_a_raw);
    std::string b = normalize_team_name(team_b_raw);
    if (a > b) std::swap(a, b);  // alphabetical order for consistency
    return date + "|" + a + "|" + b;
}

// ── EntityResolver class ──────────────────────────────────────────────────────
class EntityResolver {
public:
    /**
     * Group MatchRecords from all three sources by composite key.
     * Returns a map: composite_key → vector of records (one per source).
     */
    std::unordered_map<std::string, std::vector<std::string>>
    resolve(const std::vector<std::string>& sportradar_records,
            const std::vector<std::string>& dsg_records,
            const std::vector<std::string>& beln_records) {
        // TODO: parse each source's records, build composite keys, group
        return {};
    }
};
