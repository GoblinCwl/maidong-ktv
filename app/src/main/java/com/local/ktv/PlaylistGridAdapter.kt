package com.local.ktv

import android.content.Context
import android.graphics.Color
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.widget.BaseAdapter
import android.widget.FrameLayout
import android.widget.LinearLayout
import android.widget.TextView
import kotlin.math.ceil

class PlaylistGridAdapter(
    private val context: Context,
    private val playlists: List<Array<String?>>,
    private val onPlaylistClick: (Array<String?>) -> Unit,
) : BaseAdapter() {
    private val density = context.resources.displayMetrics.density

    override fun getCount(): Int = ceil(playlists.size / COLUMN_COUNT.toDouble()).toInt()
    override fun getItem(position: Int): Any = position
    override fun getItemId(position: Int): Long = position.toLong()

    override fun getView(position: Int, convertView: View?, parent: ViewGroup): View {
        val row = (convertView as? LinearLayout) ?: LinearLayout(context).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER
        }
        row.removeAllViews()
        repeat(COLUMN_COUNT) { column ->
            val playlist = playlists.getOrNull(position * COLUMN_COUNT + column)
            row.addView(
                playlist?.let(::createTile) ?: View(context),
                LinearLayout.LayoutParams(0, dp(92), 1f).apply {
                    setMargins(dp(3), dp(3), dp(3), dp(3))
                },
            )
        }
        return row
    }

    private fun createTile(playlist: Array<String?>): View = FrameLayout(context).apply {
        setBackgroundResource(R.drawable.bg_deck_card)
        isClickable = true
        isFocusable = true
        val name = playlist.getOrNull(1).orEmpty()
        setAccessibleFocus(
            "focus:playlist:${playlist.getOrNull(0) ?: name}",
            "歌单，$name",
        )

        addView(TextView(context).apply {
            text = name
            textSize = 19f
            setTextColor(Color.WHITE)
            gravity = Gravity.CENTER
            maxLines = 2
            ellipsize = android.text.TextUtils.TruncateAt.END
            setPadding(dp(8), 0, dp(8), 0)
        }, FrameLayout.LayoutParams(-1, -1))
        setOnClickListener { onPlaylistClick(playlist) }
        TvFocusStyler.install(this)
    }

    private fun dp(value: Int): Int = (value * density + 0.5f).toInt()

    companion object {
        private const val COLUMN_COUNT = 4
    }
}
