package com.local.ktv

import android.graphics.Color
import android.graphics.drawable.ColorDrawable
import android.graphics.drawable.StateListDrawable

internal fun deckSelection(selected:Boolean=false) = StateListDrawable().apply {
    addState(intArrayOf(android.R.attr.state_pressed),ColorDrawable(0xff266050.toInt()))
    addState(intArrayOf(android.R.attr.state_focused),ColorDrawable(0xff1c4942.toInt()))
    addState(intArrayOf(),ColorDrawable(if(selected)0xff182e2b.toInt() else Color.TRANSPARENT))
}
