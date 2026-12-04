/* Portrait of Ruin Dual 0.28: RetroAchievements, softcore only (ra.c). */
#ifndef POR_RA_H
#define POR_RA_H

#include <stddef.h>
#include <stdint.h>

/* Our own events, past rc_client's (RC_CLIENT_EVENT_*, 1-19). */
#define POR_RA_EV_LOGIN 100   /* id: 0 or rc_client's error; title: the user's name or the error */
#define POR_RA_EV_LOAD  101   /* id: 0 or the error; points: game id; title: the game or the error;
                                 description: "unlocked/total" */

typedef struct {
    unsigned id;
    const char *url;          /* valid until por_ra_reply(id, ...) */
    const char *post;         /* NULL for a GET */
    const char *content_type; /* NULL: application/x-www-form-urlencoded */
} por_ra_request_t;

int por_ra_init(void);                       /* the client, softcore; hooks the core. 1 = ready */
void por_ra_set_host(const char *host);      /* NULL or "": RetroAchievements.org (the test server only) */
void por_ra_login(const char *user, const char *secret, int is_token);
void por_ra_logout(void);
void por_ra_load_game(const char *rom_path); /* hashes the ROM (rcheevos' own DS hash), then loads its set */
void por_ra_unload_game(void);
void por_ra_live(int live);                  /* 1: a game is running and its RAM may be read; 0 before the
                                                core is torn down */
void por_ra_reset(void);                     /* a new game started without a state: progress starts again */
void por_ra_idle(void);                      /* while paused: pings and retries */

/* The network: the host takes each request, does it, and answers it. */
int por_ra_next_request(por_ra_request_t *out, int wait_ms);   /* 1 = a request in out */
void por_ra_reply(unsigned id, int http_status, const char *body, size_t len);
int por_ra_pending(void);                    /* requests not yet answered */

/* Events for the host's messages: "type\x1fid\x1fpoints\x1ftitle\x1fdescription\x1fframe\x1fbadge" (frame: frames
 * rc_client had looked at when it happened; badge, 0.29: the achievement's badge name, or for 101 (load) the game's
 * icon name, else ""). 0 = none waiting. */
int por_ra_poll_event(char *out, size_t size);

/* "user\x1ftoken\x1fsoftcore score" or "" if not logged in. Keep the token, never the password. */
size_t por_ra_user(char *out, size_t size);
/* "game id\x1ftitle\x1funlocked\x1ftotal\x1fhash" or "" if no game loaded. */
size_t por_ra_game(char *out, size_t size);
/* 0.29, the ACHIEVEMENTS page: the set's whole list, grouped as rc_client groups it for a player (active challenges,
 * recently unlocked, almost there, not yet sent, locked, unsupported, unlocked). malloc'd, the caller frees; NULL
 * when no set is loaded. Records split by \x1e, fields by \x1f (control characters in RA's text become spaces):
 *   the set:  "title\x1funlocked\x1ftotal\x1fpoints unlocked\x1fpoints in all\x1funsupported\x1fgame icon name"
 *   then one per achievement, in the list's order:
 *             "bucket\x1fid\x1fpoints\x1ftitle\x1fdescription\x1fprogress\x1fpercent\x1funlock time\x1ftype\x1frarity
 *              \x1fbadge name"
 *   badge / icon names (RA's "12345", "012345"): the pictures are RA's /Badge/<name>.png and /Images/<name>.png,
 *   fetched and kept by Ra.java;
 *   bucket: RC_CLIENT_ACHIEVEMENT_BUCKET_*; progress: "12/600" for a counted one, else ""; percent: 0-100;
 *   unlock time: Unix seconds, 0 = locked; type: RC_CLIENT_ACHIEVEMENT_TYPE_* (1 missable, 2 progression, 3 win);
 *   rarity: the share of RA's players who have it (softcore), 0 if the server didn't say. */
char *por_ra_list(size_t *len);
size_t por_ra_user_agent_clause(char *out, size_t size);   /* "rcheevos/12.3" */
void por_ra_frame_clock(int on);   /* tests: rc_client's clock counts frames (60 a second), not real time */

#endif
