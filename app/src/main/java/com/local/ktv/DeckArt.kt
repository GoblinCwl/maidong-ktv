package com.local.ktv

import android.graphics.*
import android.graphics.drawable.Drawable
import android.view.*
import android.widget.TextView
import android.util.TypedValue
import kotlin.math.*

/** Scalable sleeve art. Drawing is local and never requires catalog/network access. */
internal class DeckArt(private val index: Int) : Drawable() {
    private val ink = Paint(Paint.ANTI_ALIAS_FLAG)
    private val title = listOf("新歌榜", "戏曲", "广场舞")[index]
    private val sub = listOf("NEW RELEASES", "CHINESE OPERA", "DANCE FLOOR")[index]
    private val tint = intArrayOf(0xff70f4ca.toInt(), 0xffffaa89.toInt(), 0xffccbcff.toInt())[index]
    private val base = intArrayOf(0xff10655e.toInt(), 0xff9a423b.toInt(), 0xff54449a.toInt())[index]
    override fun draw(c: Canvas) {
        val w = bounds.width().toFloat()
        val h = bounds.height().toFloat()
        if (min(w,h) <= 0) return
        c.save()
        c.translate(bounds.left.toFloat(),bounds.top.toFloat())
        val rect = RectF(0f,0f,w,h)
        val r = w*.066f
        c.clipPath(Path().apply { addRoundRect(rect,r,r,Path.Direction.CW) })
        ink.shader = LinearGradient(0f,0f,w*.2f,h,base,0xff101c28.toInt(),Shader.TileMode.CLAMP)
        c.drawRect(rect,ink)
        ink.shader = null
        val u=min(w,h*.62f)
        ink.typeface=Typeface.DEFAULT_BOLD
        ink.color=tint
        ink.textSize=u*.052f
        c.drawText("0"+(index+1)+"   /   "+sub,w*.09f,h*.106f,ink)
        ink.textSize=u*.177f
        ink.color=Color.WHITE
        c.drawText(title,w*.08f,h*.25f,ink)
        val cx=w*.74f; val cy=h*.666f; val radius=min(w*.68f,h*.335f)
        c.save()
        c.translate(cx,cy)
        ink.color=0xff0a101b.toInt()
        c.drawCircle(0f,0f,radius,ink)
        ink.shader=SweepGradient(0f,0f,intArrayOf(0x001d3038,0x708caabd,0x001d3038,0x001d3038,0x509aadb9,0x001d3038),floatArrayOf(0f,.15f,.31f,.5f,.65f,1f))
        c.drawCircle(0f,0f,radius,ink); ink.shader=null
        ink.style=Paint.Style.STROKE
        ink.strokeWidth=max(1f,u*.0035f)
        ink.color=0x308daab8
        for(i in 9..25) c.drawCircle(0f,0f,radius*i/26,ink)
        ink.style=Paint.Style.FILL
        ink.color=tint
        c.drawCircle(0f,0f,radius*.31f,ink)
        ink.color=base
        c.drawCircle(0f,0f,radius*.07f,ink)
        c.restore()
        ink.color=tint
        ink.textSize=u*.061f
        c.drawText("进入歌单  ↗",w*.09f,h*.937f,ink)
        c.restore()
    }
    override fun setAlpha(alpha:Int){ink.alpha=alpha}
    override fun setColorFilter(filter:ColorFilter?){ink.colorFilter=filter}
    @Deprecated("Android") override fun getOpacity()=PixelFormat.TRANSLUCENT
}

/** Line icons scaled in the same units as their labels. */
internal class DeckIcon(private val n:Int) : Drawable() {
    val paint=Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color=intArrayOf(0xff69e3bd.toInt(),0xff94cfff.toInt(),0xffc4b1ff.toInt(),0xffffc68c.toInt())[n%4]
        style=Paint.Style.STROKE; strokeWidth=1.9f; strokeCap=Paint.Cap.ROUND; strokeJoin=Paint.Join.ROUND
    }
    override fun draw(c:Canvas) {
        c.save();c.translate(bounds.left.toFloat(),bounds.top.toFloat())
        c.scale(bounds.width()/24f,bounds.height()/24f)
        fun line(vararg xy:Float) { c.drawPath(Path().apply {
            moveTo(xy[0],xy[1]); for(i in 2 until xy.size step 2) lineTo(xy[i],xy[i+1])
        },paint) }
        when(n) {
            0 -> {line(5f,19f,5f,12f);line(12f,19f,12f,4f);line(19f,19f,19f,8f)}
            1 -> {c.drawCircle(6f,17f,3f,paint);c.drawCircle(17f,15f,3f,paint);line(9f,17f,9f,6f,20f,4f,20f,15f)}
            2 -> {c.drawCircle(12f,8f,4f,paint);c.drawArc(RectF(4f,15f,20f,27f),180f,180f,false,paint)}
            3 -> line(3f,19f,3f,5f,10f,5f,12f,8f,21f,8f,21f,19f,3f,19f)
            4 -> {c.drawCircle(12f,12f,9f,paint);line(12f,7f,12f,12f,16f,14f)}
            5 -> c.drawPath(Path().apply {moveTo(12f,21f);cubicTo(-8f,7f,8f,-1f,12f,8f);cubicTo(16f,-1f,32f,7f,12f,21f)},paint)
            else -> for(x in listOf(4f,14f)) for(y in listOf(4f,14f)) c.drawRoundRect(RectF(x,y,x+6,y+6),1f,1f,paint)
        }
        c.restore()
    }
    override fun setAlpha(alpha:Int){paint.alpha=alpha}
    override fun setColorFilter(filter:ColorFilter?){paint.colorFilter=filter}
    @Deprecated("Android") override fun getOpacity()=PixelFormat.TRANSLUCENT
}

internal fun styleDeckCards(root: View) {
    listOf(R.id.home_card_rank,R.id.home_card_song,R.id.home_card_singer,R.id.home_card_local,
        R.id.home_card_regular,R.id.home_card_favorite,R.id.home_card_category).forEachIndexed { index,id ->
        val card=root.findViewById<TextView>(id)
        val icon=DeckIcon(index)
        card.gravity=Gravity.CENTER
        card.setSingleLine()
        card.setTypeface(Typeface.DEFAULT_BOLD)
        fun size() {
            if(card.width<=0 || card.height<=0) return
            val unit=min(card.height*.27f,card.width/(card.text.length+2.7f))
            icon.setBounds(0,0,(unit*1.22f).toInt(),(unit*1.22f).toInt())
            card.setCompoundDrawables(icon,null,null,null)
            card.compoundDrawablePadding=(unit*.42f).toInt()
            val pad=((card.width-unit*(card.text.length+1.64f))/2).toInt().coerceAtLeast(0)
            card.setPadding(pad,0,pad,0)
            card.setTextSize(TypedValue.COMPLEX_UNIT_PX,unit)
        }
        card.addOnLayoutChangeListener { _,l,t,r,b,ol,ot,or,ob -> if(r-l!=or-ol || b-t!=ob-ot) size() }
        size()
    }
}

/** Only drawn while the video surface has no song. */
internal class DeckIdle : Drawable() {
    private val p=Paint(Paint.ANTI_ALIAS_FLAG)
    override fun draw(c:Canvas) {
        val w=bounds.width().toFloat()
        val h=bounds.height().toFloat()
        if(w<=0 || h<=0) return
        c.save()
        c.translate(bounds.left.toFloat(),bounds.top.toFloat())
        val rect=RectF(0f,0f,w,h)
        c.clipPath(Path().apply { addRoundRect(rect,h*.045f,h*.045f,Path.Direction.CW) })
        p.shader=LinearGradient(0f,0f,w,h,0xff173c43.toInt(),0xff101a32.toInt(),Shader.TileMode.CLAMP)
        c.drawRect(rect,p)
        p.shader=null
        p.style=Paint.Style.STROKE
        p.strokeWidth=h*.003f
        for(i in 0..40){
            val t=i/40f
            p.color=Color.argb(58+(t*85).toInt(),(80+110*t).toInt(),(248-95*t).toInt(),222)
            val y=h*(.64f+t*.34f)
            c.drawPath(Path().apply {
                moveTo(-w*.05f,y)
                cubicTo(.38f*w,h*(.9f+t*.5f),w*.59f,h*(.1f+t*1.3f),w*.77f,h*(.43f+t*.25f))
                cubicTo(.86f*w,h*(.5f-t*.24f),w*.92f,h*(.2f+t*.8f),1.06f*w,h*(.12f+t*.23f))
            },p)
        }
        p.style=Paint.Style.FILL
        p.typeface=Typeface.DEFAULT_BOLD
        p.color=0xff85f4ce.toInt()
        p.textSize=h*.043f
        c.drawText("DECK    /    KARAOKE",w*.07f,h*.204f,p)
        p.color=Color.WHITE
        p.textSize=h*.115f
        c.drawText("今天想唱什么？",w*.063f,h*.397f,p)
        p.typeface=Typeface.DEFAULT
        p.textSize=h*.053f
        p.color=0xffc9e5e2.toInt()
        c.drawText("按 X 快搜    ·    按 View 打开目录",w*.07f,h*.53f,p)
        c.restore()
    }
    override fun setAlpha(alpha:Int) { p.alpha=alpha }
    override fun setColorFilter(filter:ColorFilter?) { p.colorFilter=filter }
    @Deprecated("Android") override fun getOpacity()=PixelFormat.TRANSLUCENT
}
