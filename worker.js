const CORS_HEADERS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Methods': 'POST, OPTIONS',
  'Access-Control-Allow-Headers': 'Content-Type',
};

export default {
  async fetch(request, env) {
    if (request.method === 'OPTIONS') {
      return new Response(null, { headers: CORS_HEADERS });
    }

    const url = new URL(request.url);

    // ── Token exchange ────────────────────────────────────────────────────
    if (url.pathname === '/api/token') {
      const { code } = await request.json();
      if (!code) return json({ error: 'Missing code' }, 400);

      const response = await fetch('https://discord.com/api/oauth2/token', {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: new URLSearchParams({
          client_id: env.DISCORD_CLIENT_ID,
          client_secret: env.DISCORD_CLIENT_SECRET,
          grant_type: 'authorization_code',
          code,
        }),
      });

      const data = await response.json();
      if (!response.ok) return json(data, response.status);
      return json({ access_token: data.access_token });
    }

    // ── Save pet data (pet_data table) ────────────────────────────────────
    if (url.pathname === '/api/save' && request.method === 'POST') {
      const body = await request.json();
      const {
        guild_id, name, raccooin, relationship_points,
        relationship_level_num, relationship_level_name,
        last_interaction_type, last_interaction_by_id, last_interaction_by_name,
        last_level_up_by_id, last_level_up_by_name, last_level_up_at,
        caused_level_up,
        // stat increments sent from frontend
        inc_feed, inc_water, inc_pet,
        inc_items, inc_bubble_tea, inc_steamed_buns, inc_ramen,
        inc_tictactoe_played, inc_tictactoe_won, inc_tictactoe_lost,
        inc_memory_played, inc_memory_won, inc_memory_lost,
        inc_sushi_played, inc_sushi_rc,
        inc_scramble_played, inc_scramble_won, inc_scramble_lost,
        inc_catcher_played, inc_catcher_rc, inc_catcher_rp,
        inc_fortune_played, inc_fortune_rc, inc_fortune_rp,
        inc_rp_feed, inc_rp_water, inc_rp_pet, inc_rp_items, inc_rp_minigames,
        inc_rc_spent, inc_rc_earned,
        current_rc, current_rp,
      } = body;

      if (!guild_id) return json({ error: 'Missing guild_id' }, 400);

      const now = new Date().toISOString();

      // Build the upsert payload — only send fields that exist
      const petPayload = {
        guild_id,
        name: name || 'Luna',
        raccooin: raccooin ?? 100,
        relationship_points: relationship_points ?? 0,
        relationship_level_num: relationship_level_num ?? 1,
        relationship_level_name: relationship_level_name ?? 'Strangers',
        last_interaction_at: now,
        last_interaction_type: last_interaction_type || null,
        last_interaction_by_id: last_interaction_by_id || null,
        last_interaction_by_name: last_interaction_by_name || null,
      };

      if (caused_level_up && last_level_up_by_id) {
        petPayload.last_level_up_at = last_level_up_at || now;
        petPayload.last_level_up_by_id = last_level_up_by_id;
        petPayload.last_level_up_by_name = last_level_up_by_name || 'Unknown';
      }

      // Increment counters via RPC so we don't overwrite concurrent changes
      const rpcPayload = {
        p_guild_id: guild_id,
        p_inc_interactions: 1,
        p_inc_feed:           inc_feed          ?? 0,
        p_inc_water:          inc_water         ?? 0,
        p_inc_pet:            inc_pet           ?? 0,
        p_inc_items:          inc_items         ?? 0,
        p_inc_bubble_tea:     inc_bubble_tea    ?? 0,
        p_inc_steamed_buns:   inc_steamed_buns  ?? 0,
        p_inc_ramen:          inc_ramen         ?? 0,
        p_inc_ttt_played:     inc_tictactoe_played ?? 0,
        p_inc_ttt_won:        inc_tictactoe_won    ?? 0,
        p_inc_ttt_lost:       inc_tictactoe_lost   ?? 0,
        p_inc_memory_played:  inc_memory_played ?? 0,
        p_inc_memory_won:     inc_memory_won    ?? 0,
        p_inc_memory_lost:    inc_memory_lost   ?? 0,
        p_inc_sushi_played:   inc_sushi_played  ?? 0,
        p_inc_sushi_rc:       inc_sushi_rc      ?? 0,
        p_inc_scramble_played:inc_scramble_played ?? 0,
        p_inc_scramble_won:   inc_scramble_won  ?? 0,
        p_inc_scramble_lost:  inc_scramble_lost ?? 0,
        p_inc_catcher_played: inc_catcher_played ?? 0,
        p_inc_catcher_rc:     inc_catcher_rc    ?? 0,
        p_inc_catcher_rp:     inc_catcher_rp    ?? 0,
        p_inc_fortune_played: inc_fortune_played ?? 0,
        p_inc_fortune_rc:     inc_fortune_rc    ?? 0,
        p_inc_fortune_rp:     inc_fortune_rp    ?? 0,
        p_inc_rp_feed:        inc_rp_feed       ?? 0,
        p_inc_rp_water:       inc_rp_water      ?? 0,
        p_inc_rp_pet:         inc_rp_pet        ?? 0,
        p_inc_rp_items:       inc_rp_items      ?? 0,
        p_inc_rp_minigames:   inc_rp_minigames  ?? 0,
        p_inc_rc_spent:       inc_rc_spent      ?? 0,
        p_inc_rc_earned:      inc_rc_earned     ?? 0,
        p_caused_level_up:    caused_level_up   ?? false,
        p_current_rc:         current_rc        ?? 0,
        p_current_rp:         current_rp        ?? 0,
      };

      // Run upsert + increment atomically via RPC
      const [upsertRes, rpcRes] = await Promise.all([
        supabasePost(env, 'pet_data', petPayload),
        supabaseRpc(env, 'increment_pet_stats', rpcPayload),
      ]);

      if (!upsertRes.ok) {
        const err = await upsertRes.json();
        return json({ error: 'pet_data upsert failed', detail: err }, upsertRes.status);
      }

      return json({ success: true });
    }

    // ── Log action (activity_log + user_guild_data + user_global_data) ───
    if (url.pathname === '/api/action' && request.method === 'POST') {
      const body = await request.json();
      const {
        guild_id, user_id, username,
        action_type, action_detail, result,
        rp_gained, rc_spent, rc_earned,
        pet_rp_before, pet_rp_after,
        pet_rc_before, pet_rc_after,
        relationship_level_before, relationship_level_after,
        level_name_before, level_name_after,
        caused_level_up,
      } = body;

      if (!guild_id || !user_id || !action_type) {
        return json({ error: 'Missing required fields: guild_id, user_id, action_type' }, 400);
      }

      const now = new Date().toISOString();

      // 1. Insert into activity_log
      const logPayload = {
        guild_id, user_id,
        username:                   username || 'Unknown',
        action_type,
        action_detail:              action_detail || null,
        result:                     result || null,
        rp_gained:                  rp_gained ?? 0,
        rc_spent:                   rc_spent ?? 0,
        rc_earned:                  rc_earned ?? 0,
        pet_rp_before:              pet_rp_before ?? null,
        pet_rp_after:               pet_rp_after ?? null,
        pet_rc_before:              pet_rc_before ?? null,
        pet_rc_after:               pet_rc_after ?? null,
        relationship_level_before:  relationship_level_before ?? null,
        relationship_level_after:   relationship_level_after ?? null,
        level_name_before:          level_name_before || null,
        level_name_after:           level_name_after || null,
        caused_level_up:            caused_level_up ?? false,
        created_at:                 now,
      };

      const logRes = await supabasePost(env, 'activity_log', logPayload, false);
      if (!logRes.ok) {
        const err = await logRes.json();
        return json({ error: 'activity_log insert failed', detail: err }, logRes.status);
      }

      // 2 & 3. Update user_guild_data and user_global_data atomically via RPC
      const [guildRes, globalRes] = await Promise.all([
        supabaseRpc(env, 'upsert_user_guild_data', {
          p_user_id: user_id, p_guild_id: guild_id, p_username: username || 'Unknown',
          p_action_type: action_type, p_rp_gained: rp_gained ?? 0,
          p_rc_spent: rc_spent ?? 0, p_rc_earned: rc_earned ?? 0,
          p_result: result || null, p_now: now,
        }),
        supabaseRpc(env, 'upsert_user_global_data', {
          p_user_id: user_id, p_username: username || 'Unknown',
          p_guild_id: guild_id, p_action_type: action_type,
          p_rp_gained: rp_gained ?? 0, p_rc_spent: rc_spent ?? 0,
          p_rc_earned: rc_earned ?? 0, p_result: result || null, p_now: now,
        }),
      ]);

      if (!guildRes.ok) {
        const err = await guildRes.json();
        return json({ error: 'user_guild_data failed', detail: err }, guildRes.status);
      }
      if (!globalRes.ok) {
        const err = await globalRes.json();
        return json({ error: 'user_global_data failed', detail: err }, globalRes.status);
      }

      return json({ success: true });
    }

    return json({ error: 'Not found' }, 404);
  }
};

// ── Helpers ──────────────────────────────────────────────────────────────
function supabasePost(env, table, payload, upsert = true) {
  return fetch(`${env.SUPABASE_URL}/rest/v1/${table}`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'apikey': env.SUPABASE_SERVICE_KEY,
      'Authorization': `Bearer ${env.SUPABASE_SERVICE_KEY}`,
      'Prefer': upsert ? 'resolution=merge-duplicates' : 'return=minimal',
    },
    body: JSON.stringify(payload),
  });
}

function supabaseRpc(env, fnName, params) {
  return fetch(`${env.SUPABASE_URL}/rest/v1/rpc/${fnName}`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'apikey': env.SUPABASE_SERVICE_KEY,
      'Authorization': `Bearer ${env.SUPABASE_SERVICE_KEY}`,
    },
    body: JSON.stringify(params),
  });
}

function json(data, status = 200) {
  return new Response(JSON.stringify(data), {
    status,
    headers: { ...CORS_HEADERS, 'Content-Type': 'application/json' },
  });
}