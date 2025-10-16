import streamlit as st
import pandas as pd
from pathlib import Path
import sqlite3

BASE_DIR = Path().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "data_storage.db"
DATA_DIR.mkdir(parents=True, exist_ok=True)

conn = sqlite3.connect(DB_PATH)
conn.execute("PRAGMA foreign_keys = ON")

st.set_page_config(page_title="联合信息管理系统", page_icon="🌱", layout="wide")
st.title("🌱 联合信息管理系统")
st.caption("一个简单的事务跟踪工具，帮助你记录和管理各类信息")

conn.execute(
    """
        CREATE TABLE IF NOT EXISTS person(
        person_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name VARCHAR(50) NOT NULL,
        gender TEXT,
        phone VARCHAR(15),
        address TEXT,
        birthday DATETIME		
        );
    """
)
person_items = ['person_id', 'name', 'gender', 'phone', 'address', 'birthday']

conn.execute(
    """
        CREATE TABLE IF NOT EXISTS schedules (
        schedule_id INTEGER PRIMARY KEY AUTOINCREMENT,
        person_id INTEGER NOT NULL,
        title VARCHAR(200) NOT NULL,
        priority TEXT,
        status TEXT,
        location VARCHAR(200),
        FOREIGN KEY (person_id) REFERENCES person(person_id) ON DELETE CASCADE
    );
    """
)
schedules_items = ['schedule_id', 'person_id', 'title', 'priority', 'status', 'location']


def search_person():
    sql = "SELECT person_id, name FROM person"
    d_cursor = conn.execute(sql)
    d = d_cursor.fetchall()
    person_list = [f"{person_id}-{name}" for person_id, name in d]
    return person_list


def search_schedules():
    sql = "SELECT schedule_id, title FROM schedules"
    d_cursor = conn.execute(sql)
    d = d_cursor.fetchall()
    schedules_list = [f"{schedule_id}-{title}" for schedule_id, title in d]
    return schedules_list


tab1, tab2, tab3 = st.tabs(["📝 添加记录", "📊 展示记录", "ℹ️ 删改记录"])

with tab1:
    st.subheader("添加新记录")
    col1, col2 = st.columns(2)
    with col1:
        with st.form("person_form", clear_on_submit=True):
            name = st.text_input("姓名")
            gender = st.selectbox("性别", ["男性", "女性", "其它"])
            phone = st.text_input("手机号码")
            address = st.text_area("家庭住址")
            birthday = st.date_input("出生日期")
            submit = st.form_submit_button("保存", type="primary")

        if submit:
            sql = f'''
            INSERT INTO person (name, gender, phone, address, birthday)
            VALUES ("{name}", "{gender}", "{phone}", "{address}", "{birthday}");
            '''
            conn.execute(sql)
            conn.commit()
            st.success("成功提交")

    with col2:
        with st.form("schedules_form", clear_on_submit=True):
            sql_select_person = f'SELECT person_id, name FROM person '
            d_cursor = conn.execute(sql_select_person)
            d = d_cursor.fetchall()
            id_list = [f'{person_id}-{name}' for person_id, name in d]
            person = st.selectbox("id列表", id_list)
            title = st.text_input("计划标题")
            priority = st.selectbox("优先度", ["低", "中", "高"])
            status = st.selectbox("状态", ["待完成", "进行中", "已完成", "已取消"])
            location = st.text_area("计划地址")
            submit = st.form_submit_button("保存", type="primary")

        if submit:
            person_id = person.split("-")[0]
            person_id = int(person_id)
            sql = f'''
            INSERT INTO schedules (person_id, title, priority, status, location)
            VALUES ("{person_id}","{title}", "{priority}", "{status}", "{location}");
            '''
            conn.execute(sql)
            conn.commit()
            st.success("成功提交")

with tab2:
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("个人信息")
        show_person_sql = 'SELECT * FROM person'
        d_cursor = conn.execute(show_person_sql)
        d = d_cursor.fetchall()
        if d:
            frame_person = pd.DataFrame(d, columns=person_items)
            frame_person.set_index('person_id', inplace=True)
            st.write(frame_person)
        else:
            st.info("暂无个人信息")

    with col2:
        st.subheader("日程表")
        show_schedules_sql = 'SELECT * FROM schedules'
        d_cursor = conn.execute(show_schedules_sql)
        d = d_cursor.fetchall()
        if d:
            frame_schedules = pd.DataFrame(d, columns=schedules_items)
            frame_schedules.set_index('schedule_id', inplace=True)
            st.write(frame_schedules)
        else:
            st.info("暂无日程信息")

with tab3:
    st.subheader("信息改动与删除")

    # 人员信息修改部分
    p_col1, s_col2 = st.columns(2)
    with p_col1:
        person_list = search_person()
        if person_list:
            person = st.selectbox("请输入你想要改动的对象", person_list)

            # 删除人员
            delete_it = st.button("我要删除这条记录", key="删除某个人的记录", type="primary")
            if delete_it:
                person_id = int(person.split("-")[0])
                person_name = person.split("-")[1]
                conn.execute(f"DELETE FROM person WHERE person_id = {person_id}")
                conn.commit()
                st.success(f"✅ 已将{person_name}信息及相关计划信息删除")

            # 修改人员信息
            st.write("---")
            st.write("修改人员信息")
            with st.form("new_person_form", clear_on_submit=True):
                name = st.text_input("修改姓名为")
                gender = st.selectbox("修改性别为", ["男性", "女性", "其它"])
                phone = st.text_input("修改电话号码为")
                address = st.text_area("修改家庭住址为")
                birthday = st.date_input("修改出生日期为")
                submit = st.form_submit_button("保存修改", type="primary")

                if submit:
                    person_id = int(person.split("-")[0])
                    sql = f'''
                        UPDATE person 
                        SET name = '{name}', gender = '{gender}', phone = '{phone}', address = '{address}', birthday = '{birthday}'
                        WHERE person_id = {person_id};
                        '''
                    conn.execute(sql)
                    conn.commit()
                    st.success("成功修改记录")
        else:
            st.info("暂无人员信息可操作")

    with s_col2:
        schedules_list = search_schedules()
        if schedules_list:
            schedule = st.selectbox("请输入你想要改动的日程", schedules_list)

            # 删除日程
            delete_it = st.button("我要删除这条记录", key="删除日程记录", type="primary")
            if delete_it:
                schedule_id = int(schedule.split("-")[0])
                conn.execute(f"DELETE FROM schedules WHERE schedule_id = {schedule_id}")
                conn.commit()
                st.success("成功删除该条日程记录")

            # 修改日程信息
            st.write("---")
            st.write("修改日程信息")
            with st.form("new_schedule_form", clear_on_submit=True):
                title = st.text_input("计划标题")
                priority = st.selectbox("优先度", ["低", "中", "高"])
                status = st.selectbox("状态", ["待完成", "进行中", "已完成", "已取消"])
                location = st.text_area("计划地址")
                submit = st.form_submit_button("保存修改", type="primary")

                if submit:
                    schedule_id = int(schedule.split("-")[0])
                    sql = f'''UPDATE schedules 
                            SET title = '{title}', priority = '{priority}', status = '{status}', location = '{location}'
                            WHERE schedule_id = {schedule_id}'''
                    conn.execute(sql)
                    conn.commit()
                    st.success("成功修改该条日程记录")
        else:
            st.info("暂无日程信息可操作")

conn.close()